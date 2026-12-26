"""What our buildings share: walls with real openings, windows, roofs, snow, and the pictures. Same centimetres and axes as the rooms
(tools/rooms): x = 0 is the inside of the front wall, the building goes to +x, y right, z up, walls T thick.
A building file does `from bkit import *`, fills NAME, GLOWS, SHOTS, LAMPS, has build(), and ends with `run(globals())`.

    python <building>.py look front,near [full] [lit]     pictures into <work>/out/<building>_<picture>.jpg

Walls are built on a Face: u along the wall as you see it from outside, d outwards, z up."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rooms'))
import kit
kit.SIZE.update({'Clap': 160, 'Bricks': 160, 'Corrugate': 160, 'Asphalt': 180, 'Cast': 240, 'Bark': 200, 'Ice': 60, 'Rust': 80, 'Drift': 260})
kit.PRINTS = tuple(dict.fromkeys((*kit.PRINTS, 'Outside')))
from kit import *
from mathutils import noise as mn
T = 14
DARK, IRON, ZINC = (.030, .031, .034), (.07, .072, .078), (.34, .35, .36)
def n3(x, y, z=0, s=1.0): return mn.noise(Vector((x / s, y / s, z)))
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def shade(c, r, a, b): f = r.uniform(a, b); return tuple(f * q for q in c)
def tone(c, r, k=.08): f = 1 + r.uniform(-k, k); return tuple(min(1, q * f) for q in c)

PALE = {'Cast': 2, 'Bricks': 2.9}      # textures.py paints these brighter, so that a tint can lighten them: 1 is still the plain stone
_add = Model.add
def _pale(s, V, F, mat, tint=(1, 1, 1), *a, **k): f = PALE.get(mat, 1); return _add(s, V, F, mat, tuple(min(1, c / f) for c in tint), *a, **k)
Model.add = _pale
class Face:
    """One wall. gable: how much higher its middle is than its ends. slope: how much higher its right end is. holes: [u0, u1, z0, z1]."""
    def __init__(s, o, yaw, W, H, gable=0, slope=0, holes=(), z0=0): s.o, s.yaw, s.W, s.H, s.gable, s.slope, s.holes, s.z0 = o, yaw, W, H, gable, slope, list(holes), z0
    def on(s, m): return m.at((*s.o[:2], 0), (0, 0, s.yaw))
    def ends(s, z):
        if z <= s.H: return 0, s.W
        if s.gable: k = min(1, (z - s.H) / s.gable) * s.W / 2; return k, s.W - k
        if s.slope: return min(1, (z - s.H) / s.slope) * s.W, s.W
        return 0, 0
    def top(s): return s.H + s.gable + s.slope
    def spans(s, z0, z1):
        """What is left of the wall between two heights with no hole's edge between them: [u0, u1] at the bottom and at the top."""
        a, b = s.ends(z0 + .01); c, d = s.ends(z1 - .01); m = (z0 + z1) / 2; out = [(a, b, c, d)]
        for h in s.holes:
            if h[2] < m < h[3]: out = [q for p in out for q in ((p[0], min(p[1], h[0]), p[2], min(p[3], h[0])), (max(p[0], h[1]), p[1], max(p[2], h[1]), p[3])) if q[1] - q[0] > .3 or q[3] - q[2] > .3]
        return out
    def rows(s, step):
        zs = [s.z0]
        while zs[-1] < s.top() - .5: zs.append(min(s.top(), zs[-1] + step))
        return zs

def cuts(F, z0, z1): return sorted({z0, z1, *[z for h in F.holes for z in h[2:4] if z0 < z < z1], *([F.H] if z0 < F.H < z1 else [])})
def quads(F, m, z0, z1, d0, d1, mat, tint, shift=(0, 0), scale=1.0):
    c = cuts(F, z0, z1)
    for a, b in zip(c, c[1:]):
        da, db = d0 + (d1 - d0) * (a - z0) / (z1 - z0), d0 + (d1 - d0) * (b - z0) / (z1 - z0)
        for p, q, r, s in F.spans(a, b): m.add([(p, da, a), (max(p, q), da, a), (max(r, s), db, b), (r, db, b)], [[0, 1, 2, 3]], mat, tint, shift=shift, scale=scale)
def flatwall(F, m, mat, tint=(1, 1, 1), z0=None, z1=None, d=0):
    F.on(m); quads(F, m, F.z0 if z0 is None else z0, z1 or F.top(), d, d, mat, tint, (F.o[0] / 777 % 1, 0))
    for u0, u1, a, b in F.holes: m.add([(u0, d, a), (u0, -T, a), (u0, -T, b), (u0, d, b), (u1, d, a), (u1, -T, a), (u1, -T, b), (u1, d, b)], [[0, 1, 2, 3], [4, 5, 6, 7], [3, 2, 6, 7], [0, 1, 5, 4]], mat, tint, shift=(0, 0))
def clapboards(F, m, tint, seed=1, step=11.5, grime=.55, mat='Clap', lip=1.7, fallen=0.0):
    """Real boards, each lapping over the one below, some shifted, a few gone. grime: how much darker near the ground."""
    F.on(m); r = random.Random(seed); zs = F.rows(step); quads(F, m, F.z0, F.top(), -.6, -.6, 'Pine', (.16, .13, .10))
    for z0, z1 in zip(zs, zs[1:]):
        c = cuts(F, z0, z1); joints = sorted(r.uniform(0, F.W) for _ in range(max(1, int(F.W / 340))))
        for a, b in zip(c, c[1:]):
            da, db = .3 + lip * (1 - (a - z0) / step), .3 + lip * (1 - (b - z0) / step)
            for p, q, s, t in F.spans(a, b):
                e = [p] + [j for j in joints if p + 8 < j < q - 8] + [q]
                for i in range(len(e) - 1):
                    if r.random() < fallen: continue
                    u0, u1 = e[i] + (.15 if i else 0), e[i + 1]; w0 = s if i == 0 else u0; w1 = t if i == len(e) - 2 else u1
                    if w1 < w0: w0 = w1 = (w0 + w1) / 2
                    k = (1 - grime * math.exp(-(a - F.z0) / 38)) * (1 + r.uniform(-.07, .05)); g = r.uniform(-.25, .25) if a == z0 else 0; c_ = tuple(q_ * k for q_ in tint); sh = (r.random(), r.random())
                    m.add([(u0, da + g, a - (.5 if a == z0 else 0)), (u1, da - g, a - (.5 if a == z0 else 0)), (w1, db, b), (w0, db, b), (u0, 0, a - .5), (u1, 0, a - .5)], [[0, 1, 2, 3], [4, 5, 1, 0]], mat, c_, shift=sh)
def battens(F, m, tint, seed=1, step=24, mat='Clap', w=5):
    """Upright boards with a lath over every joint."""
    F.on(m); r = random.Random(seed); n = max(1, round(F.W / step)); st = F.W / n; quads(F, m, F.z0, F.top(), -.8, -.8, 'Pine', (.12, .10, .08))
    for i in range(n):
        u0, u1 = i * st, (i + 1) * st; mid = (u0 + u1) / 2; top = lambda u: F.H + (F.gable * (1 - abs(2 * u / F.W - 1)) if F.gable else F.slope * u / F.W); k = tone(tint, r, .10); sh = (r.random(), r.random()); d = r.uniform(-.3, .3)
        for a, b in _free(F, mid, F.z0 + r.uniform(0, 3), None): ta, tb = (top(u0), top(u1)) if b is None else (b, b); m.add([(u0, d, a), (u1, d, a), (u1, d, tb), (u0, d, ta)], [[0, 1, 2, 3]], mat, k, along=2, shift=sh)
        if i:
            for a, b in _free(F, u0, F.z0, None): m.box((u0 - w / 2, 0, a), (u0 + w / 2, 2.2, (top(u0) - 1) if b is None else b), mat, tone(tint, r, .10), .4, 1, along=2)
def _free(F, u, z0, z1):
    out = [(z0, z1)]
    for h in F.holes:
        if h[0] - 1 < u < h[1] + 1: out = [q for a, b in out for q in ((a, h[2] if b is None else min(b, h[2])), (max(a, h[3]), b)) if q[1] is None or q[1] - q[0] > 1]
    return out
def logs(F, m, tint=(1, 1, 1), seed=1, r0=13, out=26):
    """Round logs, chinked, their ends standing out past the corners by out; walls meeting it must start half a log higher (z0)."""
    F.on(m); r = random.Random(seed); z = F.z0
    quads(F, m, F.z0, F.top(), -2, -2, 'Cast', (.75, .70, .62))
    while z < F.top() - 4:
        z1 = min(z + 2 * r0 - 2, F.top()); c = [q for q in cuts(F, z, z1)]; mid = z + r0 - 1; k = tone(tint, r, .16); wob = r.uniform(-.8, .8)
        for p, q, s, t in F.spans(max(z, mid - .5), min(z1, mid + .5) if mid + .5 > z + 1 else z1):
            p, q = max(p, s), min(q, t)
            if q - p < 4: continue
            a, b = (p - out if p < 1 and mid < F.H else p), (q + out if q > F.W - 1 and mid < F.H else q); n = max(2, int((b - a) / 120)); sd = r.random() * 99
            m.tube([(a + (b - a) * i / n, -r0 * .35 + .9 * n3(i * .7, sd), mid + wob + .8 * n3(sd, i * .6)) for i in range(n + 1)], [r0 * (1 + .05 * n3(i * .5, sd, 3)) for i in range(n + 1)], 'Bark', k, 8)
        z += 2 * r0 - 2

# ---- openings
def frame(m, u0, u1, z0, z1, d0, d1, w, mat, tint, bottom=True, bevel=.5):
    """Four bars round a hole, inside its edges if w is positive, outside if negative."""
    a, b, c, e = (u0, u1, z0, z1) if w > 0 else (u0 + w, u1 - w, z0 + (w if bottom else 0), z1 - w); w = abs(w)
    m.box((a, d0, c), (a + w, d1, e), mat, tint, bevel, 1, along=2); m.box((b - w, d0, c), (b, d1, e), mat, tint, bevel, 1, along=2); m.box((a + w, d0, e - w), (b - w, d1, e), mat, tint, bevel, 1, along=0)
    if bottom: m.box((a + w, d0, c), (b - w, d1, c + w), mat, tint, bevel, 1, along=0)
def window(F, m, h, snow=None, panes=(2, 2), trim=(.72, .72, .69), sash=None, casing=10, mat='Clap', frost=True, broken=(), sill=True, hung=True, seed=1, proud=0):
    """A wooden window: casing, sill, two sashes, bars, glass. snow: the model that gets the snow on its sill. broken: panes without glass. proud: how much further the casing stands out, on a wall of logs."""
    F.on(m); u0, u1, z0, z1 = h; sash = sash or trim; r = random.Random(seed); frame(m, u0, u1, z0, z1, -T, .5, 3, mat, trim)
    if casing: frame(m, u0, u1, z0, z1, -.5, 3.2 + proud, -casing, mat, trim, bottom=False); m.box((u0 - casing - 3, 0, z1 + casing), (u1 + casing + 3, 5.5 + proud, z1 + casing + 3), mat, trim, .5, 1)
    if sill: m.box((u0 - casing - 2, -3, z0 - 4), (u1 + casing + 2, 7 + proud, z0), mat, trim, .8, 1); m.box((u0 - casing, 0, z0 - 13), (u1 + casing, 2.6 + proud, z0 - 4), mat, trim, .4, 1)
    a, b, c, e = u0 + 3, u1 - 3, z0 + 3, z1 - 3; mid = (c + e) / 2 + 2; nu, nz = panes
    for q0, q1, d in (((c, mid, -6.5), (mid - 3, e, -3.5)) if hung else ((c, e, -5),)):
        frame(m, a, b, q0, q1, d - 1.6, d + 1.6, 4, mat, sash, bevel=.3); k = max(1, nz // 2) if hung else nz
        for i in range(1, nu): u = a + 4 + (b - a - 8) * i / nu; m.box((u - .9, d - 1, q0 + 4), (u + .9, d + 1, q1 - 4), mat, sash, .2, 1)
        for i in range(1, k): z = q0 + 4 + (q1 - q0 - 8) * i / k; m.box((a + 4, d - 1, z - .9), (b - 4, d + 1, z + .9), mat, sash, .2, 1)
        for i in range(nu):
            for j in range(k):
                p = (i, j + (0 if d < -4 or not hung else k)); U0, U1 = a + 4 + (b - a - 8) * i / nu, a + 4 + (b - a - 8) * (i + 1) / nu; Z0, Z1 = q0 + 4 + (q1 - q0 - 8) * j / k, q0 + 4 + (q1 - q0 - 8) * (j + 1) / k
                if p in broken: shards(m, U0, U1, Z0, Z1, d, r); continue
                m.add([(U0, d, Z0), (U1, d, Z0), (U1, d, Z1), (U0, d, Z1)], [[0, 1, 2, 3]], 'Glass')
                if frost: m.card([(U0, d + .3, Z0), (U1, d + .3, Z0), (U1, d + .3, Z1), (U0, d + .3, Z1)], 'Frost', (0, 0, 1, 1) if r.random() < .5 else (1, 0, 0, 1))
    if snow and sill: F.on(snow); ridge(snow, u0 - casing, u1 + casing, -2, 7, z0, r.uniform(4, 9), seed)
    if snow and casing: F.on(snow); ridge(snow, u0 - casing - 2, u1 + casing + 2, 0, 5.5, z1 + casing + 3, r.uniform(2, 4.5), seed + 5)
def shards(m, u0, u1, z0, z1, d, r):
    """What is left of a pane in its frame."""
    e = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]; c = ((u0 + u1) / 2 + r.uniform(-4, 4), (z0 + z1) / 2 + r.uniform(-4, 4))
    for i in range(4):
        a, b = e[i], e[(i + 1) % 4]; n = r.randint(1, 3)
        for k in range(n): t0, t1 = k / n, (k + 1) / n; p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (t0, t1)]; g = r.uniform(.15, .75); t = r.uniform(.2, .8); w = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); w = (w[0] + (c[0] - w[0]) * g, w[1] + (c[1] - w[1]) * g); m.add([(p[0], d, p[1]), (q[0], d, q[1]), (w[0], d, w[1])], [[0, 1, 2]], 'Glass')
def shopwindow(F, m, h, posts=1, metal=(.30, .31, .32), frost=True, transom=None, w=5):
    """Plate glass in a metal frame."""
    F.on(m); u0, u1, z0, z1 = h; frame(m, u0, u1, z0, z1, -T, 1.5, w, 'Rust', metal); n = posts + 1; es = [u0 + w + (u1 - u0 - 2 * w) * i / n for i in range(n + 1)]
    for u in es[1:-1]: m.box((u - w / 2, -9, z0 + w), (u + w / 2, 0, z1 - w), 'Rust', metal, .4, 1)
    if transom: m.box((u0 + w, -9, transom - w / 2), (u1 - w, 0, transom + w / 2), 'Rust', metal, .4, 1)
    m.box((u0 - 2, -2, z0 - 3), (u1 + 2, 5, z0), 'Rust', metal, .5, 1)
    for a, b in zip(es, es[1:]):
        for c, e in ((z0 + w, transom), (transom, z1 - w)) if transom else ((z0 + w, z1 - w),):
            m.add([(a, -5, c), (b, -5, c), (b, -5, e), (a, -5, e)], [[0, 1, 2, 3]], 'Glass')
            if frost: m.card([(a, -4.6, c), (b, -4.6, c), (b, -4.6, e), (a, -4.6, e)], 'Frost')
def behind(F, dark, lit, h, glow='WarmPane', curtain=(.30, .24, .17), drawn=.30, blind=None, d=-T - 6):
    """What stands behind a window when no room does: dark, a black sheet; lit, a glowing one. Both with curtains or a blind, so that it reads as a room."""
    u0, u1, z0, z1 = h; e = 6
    for m, mat, c in ((dark, 'Plain', (.004, .004, .005)), (lit, glow, (1, 1, 1))):
        if m is None: continue
        F.on(m); m.add([(u0 - e, d - 5, z0 - e), (u1 + e, d - 5, z0 - e), (u1 + e, d - 5, z1 + e), (u0 - e, d - 5, z1 + e)], [[0, 1, 2, 3]], mat, c)
        for p, q in ((u0 - e, u0 - e + 1), (u1 + e - 1, u1 + e)): m.box((p, d - 5, z0 - e), (q, -T, z1 + e), 'Plain', DARK, 0)
        for p, q in ((z0 - e, z0 - e + 1), (z1 + e - 1, z1 + e)): m.box((u0 - e, d - 5, p), (u1 + e, -T, q), 'Plain', DARK, 0)
        if curtain and drawn:
            w = (u1 - u0) * drawn
            for a, b in ((u0 - 3, u0 + w), (u1 - w, u1 + 3)): m.sheet(lambda u, v: (a + (b - a) * u, d + 2.0 * math.sin(u * w * .75) * (.5 + .5 * (1 - v)), z0 - 3 + (z1 - z0 + 5) * v), 26, 4, 'Wool', curtain, size=(w, z1 - z0))
        if blind: n = int((z1 - blind) / 3.2); [m.box((u0, d - 1, blind + i * 3.2), (u1, d + 1, blind + i * 3.2 + 2.2), 'Plain', (.34, .32, .27), 0) for i in range(n)]

def doorframe(F, m, h, trim=(.72, .72, .69), casing=10, mat='Clap', step=True, proud=0):
    F.on(m); u0, u1, z0, z1 = h; frame(m, u0, u1, z0, z1, -T, .5, 2.5, mat, trim, bottom=False); frame(m, u0, u1, z0, z1, -1.9, .5, 4.6, mat, trim, bottom=False)      # the second covers the gap round the leaf
    if casing: frame(m, u0, u1, z0, z1, -.5, 3.2 + proud, -casing, mat, trim, bottom=False); m.box((u0 - casing - 3, 0, z1 + casing), (u1 + casing + 3, 5.5 + proud, z1 + casing + 3), mat, trim, .5, 1)
    m.box((u0, -T, z0 - 3), (u1, 4, z0 + 1.2), 'Wood', (1, 1, 1), .5, 1)
def door(name, w, h, tint, light=None, mat='Clap', metal=False, knob=1, panels=2, broken=False):
    """A door of its own, hinged at its zero, w wide along +u (local x), its outside towards +y. light: height where its window starts."""
    m = Model(name); t = 2.2; w -= 5.6; h -= 3.6; z = 1.6; top = z + h; s = 11
    if light:
        frame(m, .3, w, z, top, -t, t, s, mat, tint, bevel=.4); m.box((s, -t, light - s), (w - s, t, light), mat, tint, .4, 1, along=0); m.add([(s, 0, light), (w - s, 0, light), (w - s, 0, top - s), (s, 0, top - s)], [[0, 1, 2, 3]], 'Glass'); m.card([(s, .4, light), (w - s, .4, light), (w - s, .4, top - s), (s, .4, top - s)], 'Frost'); zs = [(z + s, light - s)]
        if not metal: m.box((w / 2 - 1.2, -1.2, light), (w / 2 + 1.2, 1.2, top - s), mat, tint, .3, 1)
    else:
        frame(m, .3, w, z, top, -t, t, s, mat, tint, bevel=.4); zs = [(z + s, z + h * .42), (z + h * .42 + s, top - s)] if panels == 2 else [(z + s, top - s)]
        if panels == 2: m.box((s, -t, z + h * .42), (w - s, t, z + h * .42 + s), mat, tint, .4, 1, along=0)
    for a, b in zs: m.box((s - .5, -1, a - .5), (w - s + .5, 1, b + .5), mat, tuple(.93 * c for c in tint), .2, 1, along=2); m.box((s + 5, -1.6, a + 5), (w - s - 5, 1.6, b - 5), mat, tint, 1.2, 2, along=2)
    for d in (-1, 1): k = w - 5.5; m.at((k, d * t, 98), (90, 0, 0) if d < 0 else (-90, 0, 0)); m.lathe([[2.6, 0], [2.6, .5], [.9, .8], [.9, 3], [2.4, 4], [2.9, 5.6], [1.8, 7], [.01, 7.2]], 'Steel', (.85, .68, .40), 16); m.at()
    return m
def shut(F, name, h, open=0, id=None):
    """Puts a door into its hole; open in degrees, inwards."""
    a = math.radians(F.yaw); u, d = h[0] + 2.8, -4.5; place(name, (F.o[0] + u * math.cos(a) - d * math.sin(a), F.o[1] + u * math.sin(a) + d * math.cos(a), h[2]), F.yaw - open, id)

def double(F, name, h, tint, **k):
    """Two leaves, hinged at both sides: <name>L (`front_door`) and <name>R (`front_door_2`)."""
    w = (h[1] - h[0]) / 2
    for i, n in enumerate('LR'):
        q = door(name + n, w + 2.5, h[3], tint, **k)
        if i: q.bm.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        a = math.radians(F.yaw); u, d = (h[0] + 2.8, h[1] - 2.8)[i], -4.5; place(name + n, (F.o[0] + u * math.cos(a) - d * math.sin(a), F.o[1] + u * math.sin(a) + d * math.cos(a), h[2]), F.yaw, ('front_door', 'front_door_2')[i])

# ---- roofs
def gableroof(m, x0, x1, y0, y1, H, pitch, ridge='x', over=32, rake=24, mat='Asphalt', tint=(1, 1, 1), trim=(.72, .72, .69), t=9):
    """A roof over the walls x0..x1, y0..y1 whose tops are at H. Returns its two slopes as corner points (eave, eave, ridge, ridge) for the snow."""
    A = (lambda r, s, z: (r, s, z)) if ridge == 'x' else (lambda r, s, z: (s, r, z)); (r0, r1), (s0, s1) = ((x0, x1), (y0, y1)) if ridge == 'x' else ((y0, y1), (x0, x1)); mid, half = (s0 + s1) / 2, (s1 - s0) / 2; r0 -= rake; r1 += rake; m.at(); top = H + half * pitch; out = []; L = math.hypot(half + over, (half + over) * pitch)
    for k in (-1, 1):
        e, ze = mid + k * (half + over), H - over * pitch; size = SIZE[mat]; P = [A(r0, e, ze + t), A(r1, e, ze + t), A(r1, mid, top + t), A(r0, mid, top + t)]; out.append([Vector(p) for p in P])
        m.add(P, [[0, 1, 2, 3]], mat, tint, uv=[[(r0 / size, 0), (r1 / size, 0), (r1 / size, L / size), (r0 / size, L / size)]])
        m.add([A(r0, e, ze), A(r1, e, ze), A(r1, mid, top), A(r0, mid, top)], [[0, 1, 2, 3]], 'Pine', (.5, .46, .40), along=0 if ridge == 'x' else 1)
        a, b = A(r0, e - k * .6 + k * 2.4, ze - 7), A(r1, e - k * .6, ze + t - .8); m.box(a, b, 'Clap', trim, .4, 1, along=0 if ridge == 'x' else 1)
        for r, q in ((r0, -1), (r1, 1)):      # rake boards
            m.add([A(r + q * o, s, z) for o in (0, 2.4) for s, z in ((e, ze - 7), (e, ze + t - .5), (mid, top + t - .5), (mid, top - 8))], [[0, 1, 2, 3], [4, 5, 6, 7], [1, 2, 6, 5], [0, 3, 7, 4], [0, 1, 5, 4]], 'Clap', trim, along=1 if ridge == 'x' else 0)
    for r, q in ((r0 + rake, 1), (r1 - rake, -1)):      # boards behind the wall's head: no light comes out under the roof
        for k in (-1, 1): m.add([A(r + q, mid + k * half, H - 9), A(r + q, mid, top - 9), A(r + q, mid, top), A(r + q, mid + k * half, H)], [[0, 1, 2, 3]], 'Pine', (.3, .27, .23))
    for k in (-1, 1): m.add([A(r0 + rake, mid + k * (half - 1), H - 9), A(r1 - rake, mid + k * (half - 1), H - 9), A(r1 - rake, mid + k * (half - 1), H + pitch), A(r0 + rake, mid + k * (half - 1), H + pitch)], [[0, 1, 2, 3]], 'Pine', (.3, .27, .23))
    return out
def flatroof(m, x0, x1, y0, y1, H, up=45, th=20, mat='Bricks', tint=(1, 1, 1), cap=ZINC, capmat='Rust'):
    """A flat roof behind a parapet: the wall goes on to H + up."""
    m.at(); m.sheet(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, H), 1, 1, 'Asphalt', size=(x1 - x0, y1 - y0))
    for a, b in (((x0 + th, y0, H), (x0 + th, y1, H + up)), ((x1 - th, y0, H), (x1 - th, y1, H + up)), ((x0, y0 + th, H), (x1, y0 + th, H + up)), ((x0, y1 - th, H), (x1, y1 - th, H + up))): m.box(a, tuple(q + .4 for q in b), mat, tint, 0)
    for a, b in (((x0 - 3, y0 - 3), (x0 + th + 3, y1 + 3)), ((x1 - th - 3, y0 - 3), (x1 + 3, y1 + 3)), ((x0, y0 - 3), (x1, y0 + th + 3)), ((x0, y1 - th - 3), (x1, y1 + 3))): m.box((*a, H + up), (*b, H + up + 5), capmat, cap, .8, 1)

# ---- snow
def snowsheet(m, f, nu, nv, lip=1.0):
    """A sheet of snow, its ripples the right size on steep parts too. lip above 1: more points near v = 0."""
    V = [tuple(f(i / nu, (j / nv) ** lip)) for j in range(nv + 1) for i in range(nu + 1)]; m.add(V, [[a, a + 1, a + nu + 2, a + nu + 1] for j in range(nv) for i in range(nu) for a in (j * (nu + 1) + i,)], 'Drift', smooth=True, shift=(0, 0))
def ridge(m, u0, u1, d0, d1, z, h, seed=0):
    """A lump of snow lying on a ledge, in whatever frame the model is in."""
    n = max(4, int((u1 - u0) / 5)); w = (d1 - d0) / 2 + .6; mid = (d0 + d1) / 2
    def f(u, v):
        x = u0 + (u1 - u0) * u; e = min(1, 5 * min(u, 1 - u) * (u1 - u0) / 60 + .02) ** .5; k = e * (.72 + .5 * n3(x * .05, seed * 3.1) + .25 * n3(x * .17, seed)); a = math.pi * v; return (x, mid - w * math.cos(a) * (.75 + .25 * k), z - .3 + h * max(.05, k) * math.sin(a) ** .7)
    snowsheet(m, f, n, 7)
def blanket(m, Q, t=22, seed=0, bare=0.0, hang=9, cell=12, open_top=True, wind=0.0):
    """Snow on a roof slope. Q: eave, eave, ridge, ridge. bare: how much of it has slid off or melted. hang: how far it stands out over the eave."""
    m.at(); a, b, c, d = [Vector(q) for q in Q]; along = (b - a).normalized(); up = (d - a); L, W = up.length, (b - a).length; up.normalize(); nu, nv = max(6, int(W / cell)), max(5, int(L / cell))
    def f(u, v):
        U = -5 + (W + 10) * u; V = -hang + (L + hang) * (v ** 1.0); p = a + along * U + up * V; e = min(U + 5, W + 5 - U, V + hang) if open_top else min(U + 5, W + 5 - U, V + hang, L - V); q = min(1, max(0, e) / (t * .8)); rim = math.sqrt(max(0, 1 - (1 - q) ** 2))
        h = t * (1 + .38 * n3(p.x, p.y, seed, 170) + .16 * n3(p.x, p.y, seed + 4, 45) + wind * (U / W - .5)) + 1.2 * n3(p.x, p.y, seed, 14)
        if bare: k = n3(p.x, p.y, seed + 9, 110) + .35 * n3(p.x, p.y, seed + 2, 30); h *= ss(-.62 + bare, -.38 + bare, k); h -= 3 * (1 - ss(-.62 + bare, -.38 + bare, k))
        droop = 7 * (1 - ss(0, hang + 12, V + hang)); return tuple(p + Vector((0, 0, h * rim - droop - (2 if rim < .02 else 0))))
    snowsheet(m, f, nu, nv + 5, 1.7)
def drifts(m, rect, H=48, R=170, seed=0, clear=(), step=16, lee=(0, 0), floor=-13, z=0):
    """Snow blown against the walls of rect = (x0, y0, x1, y1), the outside of the house. clear: (x, y, radius) kept low, as in front of doors. lee: the way the wind blows, more snow there."""
    x0, y0, x1, y1 = rect; S = []
    for (ax, ay), (bx, by), n in (((x0, y1), (x0, y0), (-1, 0)), ((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1))):
        k = max(2, int(math.hypot(bx - ax, by - ay) / step)); S += [(ax + (bx - ax) * i / k, ay + (by - ay) * i / k, *n) for i in range(k + 1)]; g = math.atan2(n[1], n[0]); S += [(bx, by, math.cos(g + math.pi / 2 * i / 7), math.sin(g + math.pi / 2 * i / 7)) for i in range(1, 7)]
    S.append(S[0]); nv = 15
    def f(u, v):
        x, y, a, b = S[min(len(S) - 1, int(round(u * (len(S) - 1))))]; r = v ** 1.5; w = 1 + .5 * (a * lee[0] + b * lee[1]); base = H * w * (.75 + .75 * n3(x, y, seed, 190) + .22 * n3(x, y, seed + 3, 50)); out = R * (.8 + .4 * n3(x, y, seed + 7, 210)) * r; px, py = x + a * (out - 2), y + b * (out - 2)
        for cx, cy, cr in clear: base *= .06 + .94 * ss(cr * .55, cr * 1.5, math.hypot(px - cx, py - cy))
        h = max(3, base) * ((1 - r) ** 1.7) * (1 - .16 * math.exp(-(out / 14) ** 2)); return (px, py, h + 1.6 * n3(px, py, seed, 26) * (1 - r) + floor * r + z)
    m.at(); snowsheet(m, f, len(S) - 1, nv)
def icicles(m, a, b, seed=0, per=11, longest=42, gap=.35):
    r = random.Random(seed); a, b = Vector(a), Vector(b); L = (b - a).length; m.at(); s = 0
    while s < L:
        k = n3(s, seed * 7, 0, 60)
        if k > -gap + .1:
            l = longest * (.12 + .88 * r.random() ** 2.4) * (.5 + max(0, k)); p = a + (b - a) * (s / L); w = .7 + l * .035; n = 4; m.tube([(p.x + r.uniform(-.3, .3), p.y + r.uniform(-.3, .3), p.z + 1 - l * i / n) for i in range(n + 1)], [w * (1 - i / n) ** .8 + .12 + .12 * (i % 2) * w for i in range(n + 1)], 'Ice', (1, 1, 1), 6)
        s += per * r.uniform(.4, 1.5)

# ---- things on walls
def lampshade(m, at, yaw=0, tint=(.05, .09, .07), bulb='BulbWarm', arm=26):
    """A barn lamp on a bent pipe; +x of its own frame is out of the wall."""
    m.at(at, (0, 0, yaw)); m.box((0, -5, -5), (2, 5, 5), 'Rust', tint, .8); m.tube(curve([(1, 0, 0), (12, 0, 12), (arm - 4, 0, 13), (arm, 0, 2)], 5), 1.1, 'Rust', tint, 8); o = m.M.copy(); m.M = o @ Matrix.Translation((arm, 0, 0))
    m.lathe([[2.4, 3], [3, 0], [6, -3], [15, -8], [16, -9.5], [15.4, -9.5], [5.5, -4], [2, -3.6]], 'Rust', tint, 24, cap=False); m.M = o @ Matrix.Translation((arm, 0, -8)); m.ball((0, 0, 0), (3, 3, 4), bulb, seg=12, rings=8); m.at()
def meter(F, m, u, z=150):
    F.on(m); m.box((u - 10, 0, z - 18), (u + 10, 9, z + 14), 'Rust', ZINC, 1); M = m.M.copy(); m.M = M @ Matrix.Translation((u, 9, z + 2)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'); m.lathe([[8, 0], [8, 4], [7.4, 8], [4, 10], [.01, 10.4]], 'Glass', seg=20); m.lathe([[7, 0], [7, 2]], 'Plain', (.5, .5, .47), 20); m.M = M; m.tube([(u, 4, z + 14), (u, 4, F.H + 30)], 1.8, 'Rust', ZINC, 8); m.tube([(u, 4, z - 18), (u, 4, 0)], 1.6, 'Rust', ZINC, 8)
def pipe(m, pts, r=2, tint=ZINC, mat='Rust'): m.at(); m.tube(pts, r, mat, tint, 10)
def chimney(m, x, y, z0, z1, w=42, l=56, snow=None):
    m.at(); m.box((x - l / 2, y - w / 2, z0), (x + l / 2, y + w / 2, z1 - 14), 'Bricks', (.9, .9, .9), 0); m.box((x - l / 2 - 3, y - w / 2 - 3, z1 - 14), (x + l / 2 + 3, y + w / 2 + 3, z1 - 6), 'Bricks', (.8, .8, .8), .4); m.box((x - l / 2 - 5, y - w / 2 - 5, z1 - 6), (x + l / 2 + 5, y + w / 2 + 5, z1), 'Cast', (.8, .8, .8), 1); m.at((x, y, z1)); m.lathe([[11, 0], [10, 18], [8.5, 18], [8.5, 4]], 'Bricks', (1, .8, .7), 16, cap=False); m.at()
    if snow: snow.at((x - l / 2 - 4, y, z1), (0, 0, 0)); [ridge(snow, 0, l + 8, d - 6, d + 6, 0, 8, i + 3) for i, d in enumerate((-w / 2 + 2, w / 2 - 2))]; snow.at()

# ---- pictures
def stage(G):
    """Night, snow and trees round the building; none of it is exported."""
    a, b, c, d = G['OUT']; m = Model('Ground'); keep = lambda x, y: ss(0, 260, max(a - x, x - c, b - y, y - d))
    def g(x, y): return G.get('GROUND', 0) - 5 + keep(x, y) * (10 * n3(x, y, 1, 420) + 3 * n3(x, y, 2, 90)) + 1.0 * n3(x, y, 3, 22) + 60 * ss(1400, 5200, max(a - 900 - x, x - c, abs(y) - 700)) * (1 + n3(x, y, 5, 1500)) - G.get('track', lambda x, y: 0)(x, y)
    m.sheet(lambda u, v: (lambda x, y: (x, y, g(x, y)))(-2400 + 4400 * u, -2100 + 4200 * v), 260, 250, 'Drift', size=(4400, 4200)); m.sheet(lambda u, v: (lambda x, y: (x, y, G.get('GROUND', 0) - 14 if abs(y) < 2000 and -2300 < x < 1900 else g(x, y)))(-6000 + 16000 * u, -9000 + 18000 * v), 110, 120, 'Drift', size=(16000, 18000)); place('Ground')
def trees(G):
    src = os.path.expanduser(os.environ.get('TREES', '~/work/trees/import/snow_trees/')); kinds = {}; r = random.Random(G.get('SEED', 4)); a, b, c, d = G['OUT']
    if not os.path.exists(src): return
    mat = bpy.data.materials.new('Trees'); mat.use_nodes = True; nt = mat.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(src + 'T_Conifer_D.png'); p = nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0], p.inputs['Base Color']); nt.links.new(t.outputs[1], p.inputs['Alpha']); p.inputs['Roughness'].default_value = .85
    for k in ('Pine_A', 'Pine_B', 'Pine_Slim', 'Pine_Young'):
        bpy.ops.import_scene.fbx(filepath=src + 'SM_%s_LOD1.fbx' % k); o = [q for q in bpy.context.selected_objects if q.type == 'MESH'][0]; o.data.materials.clear(); o.data.materials.append(mat); kinds[k] = (o.data, o.matrix_world.copy()); [bpy.data.objects.remove(q) for q in list(bpy.context.selected_objects)]
    spots = G.get('TREES', []) + [(r.uniform(c + 250, c + 3600), r.uniform(-3800, 3800)) for _ in range(150)] + [(r.uniform(-300, c + 600), s * r.uniform(1300, 3600)) for _ in range(30) for s in (-1, 1)]
    for x, y in spots:
        if G.get('CLEARING') and G['CLEARING'](x, y): continue
        me, M = kinds[r.choice(list(kinds))]; o = bpy.data.objects.new('tree', me); bpy.context.collection.objects.link(o); s = r.uniform(.8, 1.35); o.matrix_world = Matrix.Translation(P((x, y, G.get('GROUND', 0) - 8))) @ Matrix.Rotation(r.uniform(0, 6.3), 4, 'Z') @ Matrix.Scale(s, 4) @ M
def haze(path, G, seed, eye, look_, fov, res, snowfall=1.0):
    """Lays distance haze and falling flakes over a picture, from a second quick render of how far everything is."""
    from PIL import Image, ImageFilter, ImageDraw
    sc = bpy.context.scene; m = bpy.data.materials.new('far'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); c = nt.nodes.new('ShaderNodeCameraData'); d = nt.nodes.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = 100; nt.links.new(c.outputs['View Distance'], d.inputs[0]); nt.links.new(d.outputs[0], e.inputs['Color']); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    vl = bpy.context.view_layer; vl.material_override = m; keep = sc.world; w = bpy.data.worlds.new('far'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); sc.world = w; vt = sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure; far = path[:-4] + '_far.png'
    cam = bpy.data.cameras.new('c'); cam.angle = math.radians(fov); cam.clip_start = .02; cam.clip_end = 1000; oc = bpy.data.objects.new('c', cam); bpy.context.collection.objects.link(oc); oc.location = P(eye); oc.rotation_euler = (P(look_) - P(eye)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = oc
    sc.view_settings.view_transform = 'Raw'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; sc.cycles.samples = 2; sc.cycles.use_denoising = False; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = far; bpy.ops.render.render(write_still=True); vl.material_override = None; sc.world = keep; sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = vt; bpy.data.objects.remove(oc)
    dist = np.asarray(Image.open(far).convert('L'), np.float32) / 255 * 100; os.remove(far); im = Image.open(path).convert('RGB'); W, H = im.size; glow = np.asarray(im.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(W / 60)).resize((W, H), Image.BILINEAR), np.float32); a = np.asarray(im, np.float32); k = (1 - np.exp(-dist / G.get('SIGHT', 42)))[..., None] * .86
    air = np.array([15, 21, 34], np.float32) + .55 * glow; a = a * (1 - k) + air * k + .16 * np.clip(glow - 26, 0, 255); r = np.random.default_rng(seed); fl = Image.new('L', (W, H)); q = ImageDraw.Draw(fl)
    for n, s, v in ((int(900 * snowfall), .8, 70), (int(260 * snowfall), 1.5, 95), (int(46 * snowfall), 3.2, 62)):
        for x, y in r.uniform((0, 0), (W, H), (n, 2)): z = s * r.uniform(.6, 1.3) * W / 1100; q.ellipse((x - z, y - z * 1.25, x + z, y + z * 1.25), fill=int(v * r.uniform(.4, 1)))
    f = np.asarray(fl.filter(ImageFilter.GaussianBlur(W / 1500)), np.float32)[..., None] / 255; light = np.clip(.25 + glow / 95, 0, 1.3); a = a + f * light * np.array([205, 215, 232], np.float32); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path, quality=92)
def look(G, names, full=False, lit=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); GLOW.clear(); GLOW.update(G['GLOWS']); G['build'](); hide = G['NAME'].title().replace('_', '') + ('_Dark' if lit else '_Lit')
    PLACED[:] = [p for p in PLACED if p['model'] != hide]; own = len(PLACED); G.get('EXTRA') and G['EXTRA'](); stage(G); tri = assemble(); own = {k: v for k, v in tri.items() if k not in ('Ground', 'Stand_In')}; print('models', len(own), 'triangles', sum(own.values()), sorted(own.items(), key=lambda q: -q[1])[:8]); trees(G)
    w = bpy.data.worlds.new('w'); sc = bpy.context.scene; sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.021, .034, .066, 1); w.node_tree.nodes['Background'].inputs[1].default_value = G.get('SKY', 1.0)
    l = bpy.data.lights.new('moon', 'SUN'); l.energy = G.get('MOON', .16); l.color = (.62, .76, 1); l.angle = .10; o = bpy.data.objects.new('moon', l); bpy.context.collection.objects.link(o); o.rotation_euler = Vector(G.get('MOONWAY', (.55, .5, -.62))).to_track_quat('-Z', 'Y').to_euler()
    for q in G['LAMPS']:
        if q.get('lit') and not lit: continue
        lamp(q['at'], q['w'], q.get('color', (1, .70, .40)), q.get('size', 8), q.get('to'), q.get('cone'), q.get('kind'))
    os.makedirs(WORK + 'out', exist_ok=True); res = (1280, 720) if full else (960, 540)
    for i, n in enumerate(names):
        e, k, f, x = G['SHOTS'][n]; p = WORK + 'out/%s_%s%s.jpg' % (G['NAME'], n, '_lit' if lit else ''); shot(p, e, k, f, res, 40 if full else 24, x); haze(p, G, i, e, k, f, res)
def run(G):
    if G['__name__'] == '__main__' and sys.argv[1:2] == ['look']: look(G, sys.argv[2].split(','), 'full' in sys.argv, 'lit' in sys.argv)
