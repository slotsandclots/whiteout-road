"""The shape of the dog, from nothing: soft bodies (bones, muscles, skin) melted together in a grid. Centimetres, x forward, y left, z up.
A thin medium mongrel, 56 cm at the shoulder: ribs, hips and spine show. numpy, scipy and scikit-image only; no downloaded model."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
V = lambda *a: np.array(a, float)
# --- the head has its own directions: h forward, y, u up
HEAD = V(15.5, 0, 69.5); PITCH = np.radians(-17); FH = V(np.cos(PITCH), 0, np.sin(PITCH)); FU = V(-np.sin(PITCH), 0, np.cos(PITCH))
def head(h, y, u): return HEAD + FH * h + V(0, 1, 0) * y + FU * u
EYE = V(10.3, 2.95, .75); EYE_R = 1.12; EYE_OUT = V(.80, .58, .14) / np.linalg.norm([.80, .58, .14])
def mouth_u(h): return -2.75 - .045 * (h - 9) - .45 * np.clip((13 - h) / 2, 0, 1) ** 2 - .28 * np.exp(-((h - 18.2) / 1.6) ** 2)          # the line of the lips
# --- the joints of the left side; the skeleton uses them too
J = dict(scapula=V(-2.5, 3.2, 54), shoulder=V(8.5, 6.2, 39.5), elbow=V(-1.8, 6.4, 30), wrist=V(.4, 6.0, 12.6), fpast=V(.2, 6.1, 4.8), fpaw=V(3.6, 6.3, 1.7), hip=V(-37, 4.6, 45.5), knee=V(-29.5, 7.0, 32.5), hock=V(-46.5, 6.0, 16.6), hpast=V(-44.2, 6.1, 4.8), hpaw=V(-40.8, 6.3, 1.7),
         withers=V(-3, 0, 51), back=V(-15, 0, 50.5), loin=V(-27, 0, 50), pelvis=V(-36, 0, 48.5), croup=V(-43, 0, 47.5), neck1=V(5, 0, 55.5), neck2=V(11.5, 0, 63.5), tail=[V(-44.5, 0, 48.5), V(-48.6, 0, 43.5), V(-51.2, 0, 36.5), V(-53.2, 0, 29), V(-56.4, 0, 22.5)])

TOES = ((-1.62, -.7), (-.56, .45), (.56, .45), (1.62, -.7))
CLAWS = [(V(x + fx + 1.7, 6.2 + yy * 1.06 * big, .95), V(x + fx + 2.5, 6.2 + yy * 1.1 * big, .32)) for x, big in ((3.0, 1.), (-41.4, .93)) for yy, fx in TOES]
def cone(P, a, b, ra, rb, flat=None):
    """a rounded cone from a to b; flat = (direction, factor) squeezes it"""
    a, b = V(*a), V(*b); p = P - a; ab = b - a
    if flat is not None: n, f = V(*flat[0]), flat[1]; n = n / np.linalg.norm(n); p = p + np.outer(p @ n, n) * (1 / f - 1); ab = ab + n * (ab @ n) * (1 / f - 1)
    t = np.clip(p @ ab / (ab @ ab), 0, 1); d = np.linalg.norm(p - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t); return d * (min(1, flat[1]) if flat is not None and flat[1] < .5 else 1)
def egg(P, c, r, R=None):
    p = P - V(*c); p = p @ np.array(R).T if R is not None else p; r = V(*r); k0 = np.linalg.norm(p / r, axis=1); k1 = np.linalg.norm(p / r ** 2, axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
HR = np.array([FH, V(0, 1, 0), FU])
def melt(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def cut(a, b, k): h = np.maximum(k - np.abs(-b - a), 0) / k; return np.maximum(a, -b) + h * h * k * .25

def ear_sheet():
    """half pricked: a cupped leaf that stands up, folds and falls forward"""
    from scipy.interpolate import CubicSpline
    k = np.array([0, .3, .55, .72, .88, 1]); sp = CubicSpline(k, [(1.6, 3.4, 2.2), (1.2, 4.5, 4.6), (1.6, 5.7, 6.0), (2.7, 7.0, 5.7), (3.6, 7.7, 4.2), (4.2, 7.9, 2.5)]); wd = CubicSpline(k, [2.7, 2.65, 2.3, 1.85, 1.1, .2]); s = np.linspace(0, 1, 130)[:, None]; w = np.linspace(-1, 1, 70)[None]
    c, T = sp(s[:, 0]), sp(s[:, 0], 1); T /= np.linalg.norm(T, axis=1)[:, None]; W = np.tile(V(.82, -.52, .15), (len(T), 1)); W -= (W * T).sum(1)[:, None] * T; W /= np.linalg.norm(W, axis=1)[:, None]; N = np.cross(W, T); N *= np.sign(N @ V(.5, .8, 0) + 1e-9)[:1]; r = wd(s[:, 0])
    P = c[:, None] + W[:, None] * (w[..., None] * r[:, None, None]) + N[:, None] * ((w ** 2)[..., None] * (r * .42 * (1 - s[:, 0] * .7))[:, None, None]); return P.reshape(-1, 3)
from scipy.spatial import cKDTree
EAR = cKDTree(HEAD + ear_sheet() @ HR)
def ear(P): return EAR.query(P, distance_upper_bound=6)[0].clip(0, 6) - .21
def parts():
    """(softness, box, function) for everything; both sides at once by |y|"""
    L = []
    def C(a, b, ra, rb, k=2., flat=None): a, b = V(*a), V(*b); r = max(ra, rb) + max(3.5, k + 1); L.append((k, np.minimum(a, b) - r, np.maximum(a, b) + r, lambda P: cone(P, a, b, ra, rb, flat)))
    def E(c, r, k=2., R=None): m = max(r) + max(3.5, k + 1); c = V(*c); L.append((k, c - m, c + m, lambda P: egg(P, c, r, R)))
    def chain(pts, r, k=2., flat=None, soft=.25):
        pts = [V(*p) for p in pts]; A = np.array(pts); m = max(r) + max(3.5, k + 1)
        def f(P):
            d = np.full(len(P), 99.)
            for i in range(len(pts) - 1): d = melt(d, cone(P, pts[i], pts[i + 1], r[i], r[i + 1], flat), soft) if i else cone(P, pts[0], pts[1], r[0], r[1], flat)
            return d + soft * .12
        L.append((k, A.min(0) - m, A.max(0) + m, f))
    H = lambda c, r, k=1.: E(head(*c), r, k, HR)
    HC = lambda a, b, ra, rb, k=1., flat=None: C(head(*a), head(*b), ra, rb, k, flat)
    # trunk: deep narrow chest, belly drawn up, bony back
    E((-3, 0, 42.6), (12.5, 6.6, 12.2), 1); E((-12, 0, 43.6), (12, 7.0, 10.4), 5); E((-19, 0, 45), (10, 6.3, 8), 5); C((-22, 0, 46.2), (-36, 0, 46.8), 5.4, 5.0, 5, ((0, 1, 0), .86)); E((5.0, 0, 42), (6, 5.2, 8), 5)
    C((3, 0, 53.4), (-20, 0, 52.6), 1.5, 1.3, 3.5); C((-20, 0, 52.6), (-38, 0, 52.2), 1.3, 1.4, 3.5); E((-38, 0, 47), (6.5, 5.3, 5.6), 4)
    E((-33.5, 3.7, 51.6), (2.2, 1.3, 1.5), 2); E((-44, 2.7, 46.6), (1.8, 1.4, 1.7), 2)          # hip bones, sit bones
    E((7.8, 0, 43), (3.0, 3.8, 6), 5)
    # neck
    chain(((0, 0, 48.5), (6.5, 0, 55), J['neck2'], head(2.0, 0, -.8)), (5.6, 5.0, 4.1, 3.7), 4, ((0, 1, 0), .84)); chain(((8.5, 0, 45), (13.5, 0, 55), (17.3, 0, 63)), (4.3, 3.3, 2.4), 5)
    # front leg
    C(J['scapula'], (6.2, 5.0, 41), 1.8, 2.4, 3, ((0, 1, 0), .8)); C((-4.5, 4.6, 47), (-1.2, 5.8, 35), 2.4, 2.4, 3.5, ((0, 1, 0), .75)); C((7.4, 5.7, 40), J['elbow'], 2.3, 2.1, 3); E((-3.7, 6.3, 31.2), (1.2, 1.0, 1.6), 1.5)
    chain(((-1.0, 6.4, 31), (-.6, 6.4, 27), (.1, 6.2, 20), (.5, 6.0, 14), (.6, 6.0, 12), (.3, 6.05, 9.5), (.6, 6.1, 4.4)), (2.5, 2.5, 1.65, 1.36, 1.38, 1.2, 1.25), 2, ((0, 1, 0), .88), .3); E((-1.0, 6.1, 10.4), (.6, .7, .7), .8)
    # hind leg
    E((-37, 4.2, 42.5), (7.0, 3.5, 7.6), 4); C((-36, 5.0, 45), J['knee'], 4.8, 2.7, 4, ((0, 1, 0), .7)); C((-41, 4.7, 43), (-38, 5.6, 30), 3.3, 2.0, 4, ((0, 1, 0), .75)); E((-29.2, 7.0, 32.4), (1.5, 1.5, 2.0), 2); E((-34, 6.2, 31), (4.4, 1.6, 4.4), 3)
    chain(((-31.5, 6.6, 31), (-37, 6.3, 25.8), (-42.5, 6.1, 20.8), (-45.6, 6, 17.4)), (2.9, 2.1, 1.35, 1.15), 2.5, ((0, 1, 0), .8), .3); C((-40, 5.8, 28), (-47.4, 6.0, 18), .95, .7, 1.8)
    chain(((-46.6, 6.0, 17.6), (-46.2, 6.0, 15), (-45.2, 6.05, 10), (-44.2, 6.1, 4.6)), (1.35, 1.3, 1.12, 1.18), 1.2, ((0, 1, 0), .9), .3)
    # paws: a pad and four toes held close together
    for x, big in ((3.0, 1.), (-41.4, .93)):
        E((x - 1.9, 6.2, 2.5), (2.3 * big, 1.75 * big, 1.8), 1.4); E((x - 2.0, 6.2, .9), (1.6, 1.4, .9), .6)
        for yy, fx in TOES: chain(((x - 1.4, 6.2 + yy * .72, 2.9), (x + fx - .1, 6.2 + yy * big, 2.55), (x + fx + 1.25, 6.2 + yy * 1.05 * big, 1.02)), (.72, .80 * big, .70 * big), .32, None, .3)
    for a, b in CLAWS: C(a, b, .27, .10, .12)
    # tail
    chain(J['tail'], (1.7, 1.35, 1.1, .85, .5), 3, None, .3)
    # head
    H((4.8, 0, .1), (6.2, 4.7, 4.5), 2); HC((-1.4, 0, 1.7), (3, 0, 4.0), .9, .7, 2); H((8.3, 1.6, 2.1), (3.4, 2.4, 1.9), 2); H((9.4, 2.9, 2.0), (1.5, 1.2, .8), 1.2)
    HC((9.6, 3.5, -.7), (3.8, 4.7, -1.2), .85, .9, 1.6); H((5.2, 3.3, -2.7), (3.3, 1.7, 2.7), 2)
    HC((9.5, 0, -1.0), (19.4, 0, -1.55), 2.95, 1.75, 2, ((0, 1, 0), .93)); HC((10.5, 0, .75), (20, 0, -.1), 1.25, 1.0, 1.6); H((14, 1.75, -2.05), (4.8, 1.0, 1.35), 1.2); H((18.6, .95, -1.7), (2.2, 1.0, 1.35), 1.)
    HC((5.6, 2.9, -4.0), (12, 1.9, -4.15), 1.35, 1.1, 1.4); HC((12, 1.9, -4.15), (18.4, .55, -4.0), 1.1, .85, .9); HC((8, 0, -4.2), (18, 0, -4.1), 1.5, .9, 1.2)
    H((20.55, 0, -.55), (1.25, 1.4, 1.12), .35)
    H((10.55, 3.0, .72), (1.45, 1.35, 1.35), .8)          # lids
    L.append((.5, head(-1, 3, 1) - 3, head(8, 8.5, 10) + 2, ear))
    return L
PARTS = parts()
def local(P): q = P - HEAD; return q @ FH, P[:, 1], q @ FU
def field(P):
    """distance to the skin; P may be on either side"""
    Q = P.copy(); Q[:, 1] = np.abs(Q[:, 1]); d = np.full(len(Q), 9.)
    for k, lo, hi, f in PARTS:
        i = np.flatnonzero(((Q > lo) & (Q < hi)).all(1))
        if len(i): d[i] = melt(d[i], f(Q[i]), k)
    x, y, z = Q.T
    # ribs: they run down and back; hollows between them, and behind the last one
    m = np.clip((z - 34) / 4, 0, 1) * np.clip((51.5 - z) / 3, 0, 1) * np.clip((x + 25) / 3, 0, 1) * np.clip((-3 - x) / 5, 0, 1) * np.clip((y - 2) / 2, 0, 1); ph = (x + .42 * (50 - z) - .012 * (50 - z) ** 2) / 2.95 * 2 * np.pi; d = d - m * (.17 * np.cos(ph) + .05)
    s = np.clip((3 - y) / 2, 0, 1) * np.clip((z - 50) / 2, 0, 1) * np.clip((x + 44) / 3, 0, 1) * np.clip((2 - x) / 4, 0, 1); d = d - s * .12 * np.cos(x / 2.5 * 2 * np.pi)
    d = cut(d, egg(np.c_[x, y, z], (-27.5, 7.4, 45.5), (4.2, 1.7, 4)), 2.5)          # hollow flank
    h, y, u = local(Q); near = np.flatnonzero((h > -2) & (h < 24) & (np.abs(u) < 10)); h, y, u = h[near], y[near], u[near]; H = np.c_[h, y, u]; e = d[near]
    # the eye: a ball's room behind an almond opening that slants up to the outside
    q = H - EYE; o = q @ EYE_OUT; side = np.cross(EYE_OUT, V(0, 0, 1)); side /= np.linalg.norm(side); up = np.cross(side, EYE_OUT); a, b = q @ side, q @ up; b = b + .16 * a; e = cut(e, np.linalg.norm(q, axis=1) - EYE_R - .03, .05); almond = np.maximum(np.hypot(a, b + .62) - 1.28, np.hypot(a, b - .75) - 1.30); e = cut(e, np.maximum(almond, -o), .16)
    # mouth: the slot between the lips, the room behind it, and the nostrils
    slot = np.maximum(np.maximum(np.abs(u - mouth_u(h)) - .13, 11.2 - h), -(21.5 - h)); e = cut(e, slot, .13); room = np.maximum(np.abs(u - mouth_u(h) + .15) - .75, np.maximum(cone(H, (9.5, 0, -3), (18, 0, -3.2), 2.25, 1.05), 11 - h)); e = cut(e, room, .1)
    e = cut(e, egg(H, (21.45, .62, -.45), (.75, .27, .33)), .15); e = cut(e, cone(H, (21.2, 1.05, -.62), (20.4, 1.6, -.75), .16, .08), .12); e = cut(e, cone(H, (21.95, 0, -.75), (21.2, 0, -2.6), .10, .09), .12)
    d[near] = e; return d

def axis(a, b, fine, step, small): 
    """a grid line with small steps in the places in `fine`"""
    x = [a]
    while x[-1] < b: x.append(x[-1] + (small if any(p < x[-1] < q for p, q in fine) else step))
    return np.array(x)
def build(step=.34, small=.15):
    X = axis(-60, 38, [(20, 38)], step, small); Y = axis(-10.5, 10.5, [(-7.6, 7.6)], step, small * 1.6); Z = axis(-.4, 80, [(56, 80)], step, small); n = (len(X), len(Y), len(Z)); print('grid', n); d = np.empty(n, np.float32); yz = np.stack(np.meshgrid(Y, Z, indexing='ij'), -1).reshape(-1, 2)
    for i in range(0, n[0], 16): x = X[i:i + 16]; P = np.c_[np.repeat(x, len(yz)), np.tile(yz, (len(x), 1))]; d[i:i + 16] = field(P).reshape(len(x), n[1], n[2])
    v, f, _, _ = marching_cubes(d, 0); v = np.stack([np.interp(v[:, i], np.arange(n[i]), A) for i, A in enumerate((X, Y, Z))], 1); return v, f
