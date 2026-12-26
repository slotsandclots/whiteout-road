"""The mouth of the short tunnel on the pass: cut stone round an arch, and 15 m of brick tube behind it, open at both ends so that a train can drive through.
Zero is the middle of the track in the plane of the stone face, z = 0 the field (the tops of the rails are at 55). Tunnel_Tube is a model of its own: put more of them behind each other for a longer tunnel. The mountain over it and the track are the landscape thread's.
python tunnel.py look front,near,through [full]"""
from bkit import *
NAME = 'tunnel'
GLOWS = {}
HW, SP, TOP, FW, DEEP = 260, 360, 1000, 550, 1500; OUT = (0, -FW, DEEP, FW); STONE = (1.25, 1.17, 1.02)      # half the width, where the arch starts, top and half width of the face
def inner(z): return HW if z <= SP else math.sqrt(max(0, HW * HW - (z - SP) ** 2)) if z < SP + HW else 0
def build():
    m, s, tb = Model('Tunnel_Shell'), Model('Tunnel_Snow'), Model('Tunnel_Tube'); r = random.Random(6); ring = 74
    # the face: courses of rough blocks, cut off along the ring of the arch
    z, row = -40, 0
    while z < TOP - 90:
        h = min(r.choice((44, 50, 56)), TOP - 90 - z); zz = min(z + h, TOP - 90); need = max(math.sqrt(max(0, (HW + ring - 24) ** 2 - (q - SP) ** 2)) if q > SP else HW + ring - 24 for q in (z, zz)) if min(z, zz) < SP + HW + ring - 24 else 0
        for k in (-1, 1):
            y = need if need else 0; end = FW - 96
            while y < end - 4:
                w = min(end - y, r.uniform(70, 150)); w = end - y if end - y - w < 40 else w; d = r.uniform(-4, 5); f_ = r.uniform(.72, 1.05); c = tuple(q * f_ * (.62 + .38 * ss(-40, 120, z)) * (1 - .5 * math.exp(-max(0, math.hypot(y, max(0, z - SP)) - HW - ring) / 130) * (z > SP + 60)) for q in STONE); m.box((d, k * (y + .8), z + .8), (70, k * (y + w - .8), zz - .8), 'Cast', c, 2.6, 2); y += w
        z = zz; row += 1
    m.box((14, -FW + 60, HW + SP + 20), (66, FW - 60, TOP - 60), 'Cast', tuple(.4 * q for q in STONE), 0); [m.box((14, k * (HW + 3), -40), (66, k * (FW - 60), TOP - 60), 'Cast', tuple(.4 * q for q in STONE), 0) for k in (-1, 1)]      # mortar behind the joints
    m.sheet(lambda a, b: (30, (HW + 3 + 110 * b) * math.cos(math.pi * a), SP + (HW + 3 + 110 * b) * math.sin(math.pi * a)), 40, 1, 'Cast', tuple(.4 * q for q in STONE), size=(900, 110))
    # two piers, a ledge, a parapet
    for k in (-1, 1):
        z = -40
        while z < TOP - 50: h = 74; m.box((-34, k * (FW - 100), z + .8), (74, k * FW, min(z + h, TOP - 47) - .8), 'Cast', shade(STONE, r, .8, 1.05), 5, 2); z += h
        m.box((-44, k * (FW - 108), TOP - 48), (84, k * (FW + 8), TOP + 14), 'Cast', STONE, 6, 2); m.box((-52, k * (FW - 116), TOP + 14), (92, k * (FW + 14), TOP + 30), 'Cast', STONE, 5, 2)
    m.box((-26, -FW + 60, TOP - 90), (78, FW - 60, TOP - 66), 'Cast', STONE, 4, 2); m.box((-40, -FW + 40, TOP - 66), (82, FW - 40, TOP - 46), 'Cast', STONE, 5, 2)
    for i in range(9): y = -FW + 108 + i * (2 * FW - 216) / 9; m.box((-10, y + 1, TOP - 46), (66, y + (2 * FW - 216) / 9 - 1, TOP), 'Cast', shade(STONE, r, .85, 1.05), 5, 2)
    m.box((-24, -184, TOP - 188), (6, 184, TOP - 104), 'Cast', tuple(1.05 * c for c in STONE), 3, 2)      # an empty stone field
    # the ring of the arch: cut stones, a big one at the crown, sides below
    n = 17
    for i in range(n):
        a, b = math.pi * (i + .02) / n, math.pi * (i + .98) / n; big = i == n // 2; o, d = HW + ring + (26 if big else 0), -20 if big else -13; P = [(q * math.cos(t), SP + q * math.sin(t)) for t in (a, b) for q in (HW, o)]; c = shade(STONE, r, .6, .8); m.add([(x, *p) for x in (d, 80) for p in (P[0], P[1], P[3], P[2])], [[0, 1, 2, 3], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'Cast', c)
    for k in (-1, 1):
        for i in range(7): z = -40 + i * (SP + 40) / 7; m.box((-13, k * HW, z + 1), (80, k * (HW + (ring if i % 2 else ring - 20)), z + (SP + 40) / 7 - 1), 'Cast', shade(STONE, r, .7, .95), 3, 2)
    # the tube: brick, black with soot along the crown; two iron brackets with a dead cable
    def arc(v): v *= HW * math.pi + 2 * (SP + 30); a = SP + 30; return (-HW, -30 + v) if v < a else (HW, SP - (v - a - HW * math.pi)) if v > a + HW * math.pi else (-HW * math.cos((v - a) / HW), SP + HW * math.sin((v - a) / HW))
    N = 26; full = HW * math.pi + 2 * (SP + 30)
    for j in range(N): v = (j + .5) / N; y, z = arc(v); k = 1 - .82 * ss(SP - 60, SP + HW, z); tb.sheet(lambda a, b: (70 + (DEEP - 70) * a, *arc((j + b) / N)), 6, 1, 'Bricks', tuple(k * q for q in (1.0, .86, .78)), size=(DEEP - 70, full / N), smooth=False, shift=(0, j * full / N / 100 % 1))
    for k in (-1, 1): tb.box((76, k * (HW - .6), -30), (DEEP, k * (HW + 4), 50), 'Cast', tuple(.6 * q for q in STONE), 0)
    tb.tube(curve([(90 + 235 * i / 2, -HW + 9, 330 - (14 if i % 2 else 0)) for i in range(13)], 2), 1.8, 'Rust', DARK, 5); [tb.box((90 + 235 * i - 3, -HW, 326), (90 + 235 * i + 3, -HW + 12, 334), 'Rust', IRON, 0) for i in range(7)]
    # snow on the ledges, ice from the crown and from the joints
    s.at((0, 0, 0), (0, 0, 90)); ridge(s, -FW + 100, FW - 100, -66, 40, TOP, 34, 3); ridge(s, -FW + 116, FW - 116, 8, 40, TOP - 46, 12, 4); [ridge(s, min(k * (FW + 14), k * (FW - 116)), max(k * (FW + 14), k * (FW - 116)), -90, 52, TOP + 30, 38, 5 + k) for k in (-1, 1)]; s.at()
    for i, (a, b) in enumerate(((.5, .9), (.9, 1.35), (1.7, 2.2), (2.2, 2.6))): icicles(s, (-6, HW * math.cos(a), SP + HW * math.sin(a) + 2), (-6, HW * math.cos(b), SP + HW * math.sin(b) + 2), i, longest=(70, 130, 110, 60)[i], gap=.25)
    icicles(s, (-40, -FW + 120, TOP - 66), (-40, FW - 120, TOP - 66), 9, longest=60, gap=.45)
    q = random.Random(2)
    for y, z, l in ((-HW - 130, 640, 260), (HW + 120, 560, 330), (-HW - 95, 330, 230), (HW + 60, 830, 170)):      # water that came out of the joints and froze on the way down
        for i in range(9): o, k = (i - 4) * 9 + q.uniform(-3, 3), q.uniform(.35, 1) * (1 - abs(i - 4) / 7); s.tube([(3, y + o, z + 3), (-4, y + o, z - l * k * .15), (-8, y + o, z - l * k * .5), (-7, y + o, z - l * k * .8), (-4, y + o, z - l * k)], [4, 7, 6, 4, .4], 'Ice', (1, 1, 1), 7)
    [place(q) for q in ('Tunnel_Shell', 'Tunnel_Snow', 'Tunnel_Tube')]
def EXTRA():
    g = Model('Stand_In'); [g.box((-2300, k * 75 - 3.5, 40), (DEEP + 300, k * 75 + 3.5, 55), 'Steel', (.4, .36, .33), 0) for k in (-1, 1)]; [g.box((x, -130, 26), (x + 24, 130, 40), 'Pine', (.24, .2, .16), 0) for x in range(-2300, DEEP, 62)]
    def hill(u, v): y = -3200 + 6400 * u; z = 3000 * v; e = max(0, abs(y) - 380, z - 860); return (60 + 90 * min(1, e / 40) - 60 + z * .5 + 60 * n3(y, z, 1, 300), y, z - 40) if e > 0 or z > 860 else (60, y * 1.0, 860 if z > 430 else z)
    for (p, q), (a, b) in (((0, .413), (0, 1)), ((.587, 1), (0, 1)), ((.413, .587), (.31, 1))): g.sheet(lambda u, v: hill(p + (q - p) * u, a + (b - a) * v), 60, 60, 'Drift', size=(3000, 3000))
    place('Stand_In')
GROUND = 20; LAMPS = []; MOON = .34; SKY = 1.4; SIGHT = 60; MOONWAY = (.75, .35, -.55)
SHOTS = {'front': ((-1700, -420, 190), (0, 40, 500), 58, 2.0), 'near': ((-620, 160, 170), (100, 0, 430), 80, 2.0), 'through': ((1350, 60, 200), (0, 0, 330), 70, 2.4)}
def CLEARING(x, y): return True
run(globals())
