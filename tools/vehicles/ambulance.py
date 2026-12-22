"""A county ambulance: a high-roofed van, white with an orange band. No real maker's shape or badge.
Hips of the people in it: front .10, back row -.87, height .98."""
from car import *
SETS = {'AmbBody': (['body'], 2048), 'AmbWheel': (['wheel'], 512)}
WHEELSETS = ('AmbWheel',); WHEELS = {'wheel': [(1.55, .86), (-1.85, .86)]}
PARTS = {'SM_Amb_Body': ['AmbBody', 'AmbWheel']}; TRANS = 'SM_Amb_Trans'; SNOW = {'snow': 'SM_Amb_Snow'}
PAINT = (.62, .62, .60); WEAR = .45; DIRT = .8; LOW = 1.7
SEAMS = ((1.24, .30), (1.94, .20), (2.02, .30), (.60, .10)); SPRAY = ((1.15, 1.5, 1.0), (-2.2, 1.2, 1.1), (2.9, .9, .8))
LAMPS = [(2.44, .74, .86)]; CABIN = (.35, 0, 1.85); GLOW = [((.42, .45, 2.72), (1, .04, .02)), ((.42, -.45, 2.72), (1, .04, .02))]
VIEWS = {'q': ((6.8, 4.6, 1.5), (.2, 0, 1.25), 46), 'back': ((-7.0, -4.4, 1.7), (-.5, 0, 1.3), 46), 'side': ((-.3, 10, 1.5), (-.3, 0, 1.3), 48), 'nose': ((4.7, 2.5, 1.5), (1.7, .2, 1.05), 45), 'inside': ((-2.4, -.1, 1.95), (1.2, .1, 1.15), 19), 'door': ((1.3, 3.6, 1.5), (-.35, .9, 1.35), 38)}
HW = 1.0
FA, RA, R = 1.55, -1.85, .37


def ys(x, z):
    y = HW - (.030 * ((1.15 - z) / .7) ** 2 if z < 1.15 else (z - 1.15) * .10)
    return y - (.13 * ((x - 1.35) / 1.1) ** 2 if x > 1.35 else 0)
hood_z = lambda x: 1.205 - .17 * ((x - 1.42) / 1.0) - .03 * max(0, (x - 1.42)) ** 2
def ws(y, z, off=0): return (1.43 - (z - 1.20) * .90 + .07 * (1 - (y / .98) ** 2) - .07 + off, y, z)
S_ = lambda off: side(ys, off)


def shell():
    grp('body')
    S = [(-2.95, .47), (2.38, .47), (2.40, hood_z(2.40)), (1.90, hood_z(1.90)), (1.42, 1.205), (.745, 1.965), (.70, 2.03), (-2.95, 2.03)]
    fd = P2([(-.33, .53), (1.00, .53), (1.04, .80), (1.17, .96), (1.34, 1.18), (.68, 1.935), (-.33, 1.935)], .05); fw = P2([(-.25, 1.235), (1.235, 1.235), (.665, 1.875), (-.25, 1.875)], .05)
    sd = P2([(-1.42, .53), (-.41, .53), (-.41, 1.965), (-1.42, 1.965)], .05); sw = P2([(-1.34, 1.235), (-.49, 1.235), (-.49, 1.875), (-1.34, 1.875)], .06); rw = P2([(-2.78, 1.36), (-1.62, 1.36), (-1.62, 1.86), (-2.78, 1.86)], .06)
    fa, ra = disc(FA, R + .02, .455), disc(RA, R + .02, .455)
    with both():
        panel(P2(S, .02).difference(fa).difference(ra).difference(fd.buffer(.005)).difference(sd.buffer(.005)).difference(rw), S_(0), .03, 'paint', .005, .10)
        for d, w in ((fd, fw), (sd, sw)): panel(d.difference(w), S_(.002), .035, 'paint', .006, .08); panel(d.buffer(.025).difference(d.buffer(-.025)), S_(-.036), .015, 'rubber', .003, .2); pane(w, S_)
        pane(rw, S_, 'glass'); panel(rw.buffer(-.01), S_(-.02), .008, 'frost', .002, .3)         # the back windows are whited out
        # wheel arch lips, sill, rubbing strip
        for x in (FA, RA): tube([(x + .458 * math.cos(a), ys(x + .458 * math.cos(a), R + .02 + .458 * math.sin(a)) + .002, R + .02 + .458 * math.sin(a)) for a in np.radians(np.linspace(10 if x > 0 else 13, 167 if x < 0 else 170, 30))], .013, 'paint', .0001, 8); arch(x, R + .02, .46, .55, .985)
        [tube([(a, ys(a, .47), .475), (b, ys(b, .47), .475)], .018, 'steel', n=8) for a, b in ((-2.92, -2.31), (-1.39, 1.09), (2.01, 2.37))]; box((-.40, ys(0, .40) - .06, .43), (2.6, .12, .05), 'steel', .01); box((-.38, .965, .335), (1.9, .14, .028), 'alu', .006)
        for x in (.45, -1.2): box((x, .90, .39), (.04, .10, .10), 'steel', .005)
        for a, b in ((-2.92, -2.33), (-1.38, -.45), (-.29, 1.03)): V = [(x, ys(x, z) + o, z) for x in np.linspace(a, b, 8) for z, o in ((.735, .004), (.745, .020), (.785, .020), (.795, .004))]; add(V, [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) for i in range(7) for j in range(3)] + [(0, 1, 2, 3), (28, 31, 30, 29)], 'plastic')
        # sliding door rail, handles
        box((-2.12, ys(-2, 1.21) + .002, 1.21), (1.40, .012, .028), 'black', .003)
        handle(-.20, ys(-.2, 1.12), 1.10); handle(-.55, ys(-.5, 1.12), 1.10)
        mirror_(1.10, 1.02, 1.36, .19, .27)
        # corner posts and gutters
        tube([(1.44, .955, 1.21), (.74, .905, 2.0)], .024, 'paint', n=12); tube([(-2.94, .985, .5), (-2.94, .992, 1.2), (-2.94, .912, 2.03)], .026, 'paint', .1, 12); tube([(-2.93, .918, 2.03), (.72, .918, 2.03)], .014, 'paint', n=8)
        marks_side()
        # tail lamps, marker lamps, scene lamps in the raised roof
        box((-2.965, .905, 1.02), (.035, .115, .42), 'plastic', .014); box((-2.985, .905, 1.12), (.022, .095, .19), 'lampred', .012, seg=3); box((-2.985, .905, .955), (.022, .095, .11), 'amber', .012, seg=3); box((-2.985, .905, .85), (.022, .095, .08), 'reverse', .012, seg=3)
        for x in (-2.55, .02): box((x, .900, 2.30), (.20, .06, .13), 'chrome', .018); box((x, .925, 2.30), (.17, .04, .10), 'lampred', .018, seg=3)
        box((-1.15, .902, 2.30), (.26, .06, .16), 'chrome', .018); box((-1.15, .927, 2.30), (.23, .04, .13), 'reverse', .018, seg=3)
        box((-2.93, .62, 2.30), (.06, .20, .13), 'chrome', .018); box((-2.955, .62, 2.30), (.04, .17, .10), 'lampred', .018, seg=3)
    # raised roof, windscreen
    dome(-2.955, .80, .925, 2.02, .60, 'paint', .13, .30, front=.38, crown=.02)
    dome(-2.90, .70, .845, 2.02, .53, 'cabinet', .13, .30, front=.38).data.flip_normals()          # its lining
    o = [(-.965, 1.20), (.965, 1.20), (.905, 2.03), (-.905, 2.03)]; op = poly([(-.90, 1.255), (.90, 1.255), (.845, 1.945), (-.845, 1.945)], .07)
    panel(poly(o, .01).difference(op), lambda y, z: ws(y, z), .035, 'paint', .005, .09); pane(op, lambda off: (lambda y, z: ws(y, z, off)))
    wiper(ws(.70, 1.29), ws(.10, 1.36), (1.47, .20, 1.215)); wiper(ws(-.05, 1.29), ws(-.62, 1.40), (1.47, -.50, 1.215)); box((1.455, 0, 1.196), (.12, 1.72, .03), 'plastic', .01)
    # bonnet
    hz = lambda x, y: hood_z(x) + .035 * (1 - (abs(y) / .86) ** 3) - .018 * max(0, (x - 2.24) / .20) ** 2.4
    E = [(x, ys(x, 1.05) - .018) for x in np.linspace(1.44, 2.40, 9)]; hs = poly(E + [(2.462 - .07 * (y / .87) ** 2, y) for y in np.linspace(.80, -.80, 11)] + [(x, -y) for x, y in E[::-1]], .012); panel(hs, lambda x, y: (x, y, hz(x, y)), .03, 'paint', .009, .06)
    for y in (-.30, .30): panel(rect(1.60, y - .02, 2.36, y + .02, .018), lambda a, b: (a, b, hz(a, b) + .010), .012, 'paint', .006, .06)
    front(); back()
    # floor, underside, inside walls
    box((-.55, 0, .52), (4.4, 1.80, .06), 'steel', .01); box((-.3, 0, .40), (4.6, .9, .14), 'steel', .02); cyl((-2.0, .3, .36), (-2.0, -.55, .36), .10, 'steel', 20); tube([(.4, .35, .33), (-1.4, .35, .30), (-2.6, .45, .32), (-2.98, .45, .32)], .028, 'steel', .1)
    for x in (FA, RA): cyl((x, -.80, R), (x, .80, R), .045, 'steel', 14)
    box((1.30, 0, .86), (.03, 1.86, .66), 'plastic', .005)          # firewall
    inside()


def front():
    f = lambda y, z, off=0: (2.476 - .07 * (y / .87) ** 2 - .10 * max(0, z - .95) + off, y, z)
    lh = [rect(s * .735 - .135, .765, s * .735 + .135, .945, .03) for s in (1, -1)]; g = rect(-.555, .755, .555, .955, .03)
    face = poly([(-.905, .50), (.905, .50), (.885, 1.008), (-.885, 1.008)], .012)
    for h in lh + [g]: face = face.difference(h)
    panel(face, lambda y, z: f(y, z), .03, 'paint', .007, .06)
    box((2.36, 0, .855), (.03, 1.72, .22), 'black', .004)
    for i in range(6): sweep([f(y, .775 + i * .033, -.018) for y in np.linspace(-.55, .55, 15)], [(-.012, -.006), (.012, -.003), (.012, .003), (-.012, .006)], 'plastic')
    panel(g.buffer(.008).difference(g.buffer(-.014)), lambda y, z: f(y, z, .006), .02, 'chrome', .004, .1)
    for s in (1, -1):
        h = lh[0 if s > 0 else 1]; panel(h.buffer(.006).difference(h.buffer(-.014)), lambda y, z: f(y, z, .005), .03, 'chrome', .004, .1); headlight(h.buffer(-.012), lambda off: (lambda y, z: f(y, z, -.002 + off)))
        box((2.31, s * (ys(2.31, .85) + .002), .855), (.11, .022, .12), 'amber', .008, (0, 0, s * -13), 3)
        lamp((2.478, s * .36, .70), .035, 'lampred', .02)            # flashers in the grille
    P = [(2.30, -.985, .56), (2.42, -.94, .56), (2.52, -.70, .56), (2.545, 0, .56), (2.52, .70, .56), (2.42, .94, .56), (2.30, .985, .56)]
    for z, h, x, m in ((.555, .075, 0, 'chrome'), (.46, .05, -.02, 'plastic')): sweep([Vector(p) + Vector((x, 0, z - .56)) for p in smooth_path(P, .2)], [(-.03, -h), (.012, -h), (.026, -h * .5), (.026, h * .5), (.012, h), (-.03, h)], m)
    box((2.575, 0, .55), (.012, .32, .15), 'signplate', .004); text('EMS 207', .07, 'markdark', lambda u, v: (2.5822, u, .55 + v))


def back():
    X = -2.95
    for s in (1, -1):
        d = rect(.006 if s > 0 else -.86, .60, .86 if s > 0 else -.006, 1.98, .04); w = rect(.12 if s > 0 else -.74, 1.28, .74 if s > 0 else -.12, 1.80, .05)
        panel(d.difference(w), lambda u, v: (X - .012 - .02 * (1 - (u / .9) ** 2), -u, v), .035, 'paint', .007, .1); pane(w, lambda off: (lambda u, v: (X - .012 - .02 * (1 - (u / .9) ** 2) - off, -u, v)))
        for z in (.80, 1.30, 1.82): cyl((X - .018, s * .872, z - .045), (X - .018, s * .872, z + .045), .013, 'steel', 10)
    panel(rect(-.94, .47, .94, 2.03, .02).difference(rect(-.865, .595, .865, 1.985, .04)), lambda u, v: (X, -u, v), .04, 'paint', .004, .2)
    box((X - .045, .08, 1.13), (.03, .05, .20), 'chrome', .01); box((X - .038, -.42, .74), (.012, .32, .16), 'signplate', .003); text('EMS 207', .07, 'markdark', lambda u, v: (X - .0445, -.42 - u, .74 + v))
    for s in (1, -1): tube([(X - .03, s * .80, 1.15), (X - .085, s * .80, 1.18), (X - .085, s * .80, 1.72), (X - .03, s * .80, 1.75)], .012, 'chrome', .03, 8)
    box((X - .16, 0, .47), (.30, 1.90, .07), 'steel', .012); box((X - .16, 0, .51), (.28, 1.84, .012), 'alu', .003)
    for i in range(12): box((X - .28 + i * .022, 0, .519), (.006, 1.80, .008), 'alu', .002, seg=1)
    box((X - .315, 0, .47), (.012, 1.86, .055), 'tapered', .003)


def marks_side():
    # band and letters, painted on. Laid along the side, cut at the doors
    for a, b in ((-2.93, -1.428), (-1.414, -.418), (-.402, -.338), (-.322, 1.30)):
        for z0, z1, m in ((.86, 1.00, 'markorange'), (1.015, 1.035, 'markorange')):
            xs = np.linspace(a, min(b, 1.02 if z0 < .9 else 1.15) if b > 1 else b, 14); xs = [x for x in xs if not (abs(x - RA) < .0)]
            V = [(x, ys(x, z) + .0042, z) for x in xs for z in (z0, z1)]; add(V, [(2 * i + 2, 2 * i, 2 * i + 1, 2 * i + 3) for i in range(len(xs) - 1)], m, fix=False)


def letters():
    grp('body')
    for s in (1, -1):
        f = lambda x0, z0: (lambda u, v: (x0 - s * u, s * (ys(x0 - s * u, z0 + v) + .0046), z0 + v))
        text('AMBULANCE', .15, 'markred', f(-2.18, 1.10)); text('COUNTY EMS', .10, 'markdark', f(.42, 1.115)); text('7', .17, 'markdark', f(-1.12, 1.12))
    # across the front of the raised roof and the back, on plates
    box((.60, 0, 2.115), (.02, .02, .02), 'paint', .001)
    box((-2.985, 0, 2.20), (.012, .98, .14), 'paint', .004); text('AMBULANCE', .115, 'markred', lambda u, v: (-2.9918, -u, 2.20 + v))
    # mirrored on the bonnet, to be read in a driving mirror
    text('AMBULANCE', .135, 'markred', lambda u, v: (2.24 - v, -u, hood_z(2.24 - v) + .035 * (1 - (abs(u) / .86) ** 3) + .0016)).data.flip_normals()


def inside():
    dashboard(.80, .90, 1.17, .42, .56); seat(.10, .42, .98, .50, .62, floor=.56); seat(.10, -.42, .98, .50, .62, floor=.56)
    box((.18, 0, .80), (.55, .24, .50), 'plastic', .03); box((.22, 0, 1.08), (.22, .20, .09), 'gaugeplate', .01); [box((.112, -.06 + i * .04, 1.085), (.006, .024, .03), 'lampred' if i == 1 else 'plastic', .003) for i in range(4)]; tube([(.12, .08, 1.06), (.02, .12, .95), (.05, .14, .82)], .005, 'rubber', .05, 8)
    # back row: a bench for three, then the stretcher
    for y in (.44, 0, -.44): seat(-.87, y, .98, .42, .56, False, 9, floor=.56 if y else None)
    box((-.85, 0, .69), (.40, 1.28, .26), 'plastic', .02)
    st = -2.02; cushion((st, .25, 1.02), (1.36, .54, .12), (0, 0, 0), 'pillow', .008, 3); cushion((st - .50, .25, 1.12), (.30, .42, .10), (0, 6, 0), 'pillow', .03, 1); drift(rect(st - .28, -.04, st + .66, .54, .05), lambda x, y: (x, y, 1.085), 'blanket', .05, .03, .04, 7, .9)
    for y in (.0, .50): tube([(st - .66, y, .93), (st + .66, y, .93)], .014, 'chrome'); tube([(st - .45, y, .92), (st + .40, y, .60)], .011, 'chrome', n=8); tube([(st + .45, y, .92), (st - .40, y, .60)], .011, 'chrome', n=8)
    for x in (st - .42, st + .42): [cyl((x, y - .012, .60), (x, y + .012, .60), .045, 'rubber', 18) for y in (.0, .50)]
    # cabinets on the other wall, with doors; oxygen; a drip
    box((-2.10, -.70, 1.45), (1.50, .32, 1.72), 'cabinet', .012)
    for x in (-2.60, -2.10, -1.60):
        for z, h in ((.82, .42), (1.28, .42), (1.86, .62)): box((x, -.532, z), (.46, .012, h), 'cabinet', .008); box((x + .17, -.522, z), (.02, .016, .09), 'chrome', .004)
    cyl((-2.78, .72, .58), (-2.78, .72, 1.28), .085, 'oxygen', 24, .05); cyl((-2.78, .72, 1.28), (-2.78, .72, 1.36), .025, 'chrome')
    tube([(-1.25, .55, 2.35), (-2.7, .55, 2.35)], .012, 'chrome'); box((-1.6, .55, 2.17), (.012, .10, .17), 'frost', .005); tube([(-1.6, .55, 2.09), (-1.62, .53, 1.6), (-1.75, .42, 1.15)], .003, 'frost', .1, 6)
    # lining: walls up to the raised roof, ceiling with a long lamp
    with both(): panel(P2([(-2.90, .56), (-.36, .56), (-.36, 2.03), (-2.90, 2.03)], .02, [P2([(-1.37, 1.20), (-.46, 1.20), (-.46, 1.91), (-1.37, 1.91)], .05), P2([(-2.81, 1.33), (-1.59, 1.33), (-1.59, 1.89), (-2.81, 1.89)], .05), disc(RA, R + .02, .47)]), S_(-.055), .01, 'cabinet', .003, .25); panel(P2([(-.31, .56), (.98, .56), (1.0, .80), (1.14, .96), (1.20, 1.17), (-.31, 1.17)], .03), S_(-.055), .012, 'vinyl', .004, .2); box((.25, .90, 1.10), (.42, .07, .05), 'vinyl', .016, seg=3)
    box((-1.06, 0, 2.50), (3.2, 1.50, .02), 'cabinet', .005); box((-1.6, 0, 2.48), (1.6, .16, .03), 'reverse', .01)


def bar():
    """light bar"""
    grp('body'); box((.12, 0, 2.665), (.26, 1.36, .035), 'plastic', .012)
    for y in (-.45, .45): box((.12, y, 2.638), (.10, .06, .05), 'steel', .008)
    for y, m in ((-.50, 'lampred'), (-.17, 'lampred'), (.17, 'lampred'), (.50, 'lampred')): box((.12, y, 2.735), (.24, .315, .11), m, .03, seg=3)
    box((.12, 0, 2.735), (.245, .025, .115), 'chrome', .004)


def snow():
    top = onto('body'); grp('snow')
    drift(rough(rect(-2.84, -.82, -.02, .82, .15), .10, 2, 1), top, h=.13, seed=1, edge=.18, step=.05)
    drift(poly([(1.56, -.80), (1.90, -.72), (2.02, -.30), (1.86, .15), (2.04, .55), (1.88, .76), (1.56, .80)], .12), top, h=.06, seed=2, edge=.10)
    drift(rect(1.44, -.86, 1.56, .86, .03), lambda x, y: (x, y, 1.21), h=.055, seed=3, edge=.05)
    drift(rect(-3.23, -.90, -2.99, .90, .04), lambda x, y: (x, y, .52), h=.06, seed=4, edge=.07); drift(rect(.02, -.64, .22, .64, .05), lambda x, y: (x, y, 2.787), h=.05, seed=5, edge=.06)
    with both(): drift(rect(-1.32, .90, .55, 1.03, .03), lambda x, y: (x, y, .348), h=.035, seed=6, edge=.04, step=.04)
    icicles([((-2.8, s * .985, .46), (1.9, 0, 0), 3, .7) for s in (1, -1)] + [((-.9, s * 1.03, .325), (1.4, 0, 0), 4, .7) for s in (1, -1)] + [((2.50, -.7, .41), (0, 1.4, 0), 5, .8), ((-3.26, -.9, .44), (0, 1.8, 0), 6, .8), ((-2.6, .93, 2.02), (2.6, 0, 0), 3, .6), ((-2.6, -.93, 2.02), (2.6, 0, 0), 3, .6)])


if __name__ == '__main__':
    reset(); shell(); letters(); bar(); x, y = WHEELS['wheel'][0]; wheel('wheel', x, y, R, .225); snow(); finish('ambulance')
