"""The train put together on a bit of track, for pictures: python3 train_look.py [--baked] [--n samples] [--w width] view [view...]"""
import sys
import look, train, weather
from kit import *
CARS = [('loco', 'snow_loco', 0), ('coalcar', 'snow_coal', 1), ('mail', 'snow_mail', 2), ('coach', 'snow_coach', 3), ('tank', 'snow_tank', 5)]
X = {'loco': 0, 'coalcar': -16.2, 'tank': -30.4, 'coach': -48.7, 'mail': -69.5}          # middle of every car
VIEWS = {'come': ((24, 8.5, 1.7), (2, 0, 2.2), 40), 'pass': ((-25, 14, 1.8), (-39, 0, 2.3), 30), 'coach': ((-39, 11, 1.8), (-47.6, 0, 2.4), 32), 'tank': ((-22, 13, 2.2), (-30.4, 0, 2.1), 34), 'coal': ((-4, 13, 3.0), (-17, 0, 1.9), 34), 'whole': ((14, 40, 4), (-22, 0, 2), 30), 'mail': ((-58.6, 13, 1.8), (-69.6, 0, 2.2), 34)}


class Night: LAMPS = [(8.0, .22, 3.72)]; CABIN = (5.6, 0, 3.2); FLAT = True; GLOW = [((X['coach'] + x, 0, 3.4), (1, .74, .42)) for x in (-8, -4, 0, 4, 8)]


if __name__ == '__main__':
    A = sys.argv[1:]; opt = lambda k, d: int(A[A.index(k) + 1]) if k in A else d; bk = '--baked' in A; w = opt('--w', 1280); weather.use(train)
    bpy.ops.wm.open_mainfile(filepath=WORK + 'train%s.blend' % ('_baked' if bk else '')); O = {o.name: o for o in bpy.data.objects}; parts = {}
    for o in list(O.values()):          # every part belongs to the car whose track it stands on
        if o.type != 'MESH': continue
        me = o.data; y = np.array([v.co.y for v in me.vertices]); k = np.round(y / 10).astype(int)
        if len(set(k)) > 1:
            for q in sorted(set(k)):
                c = o.copy(); c.data = me.copy(); bpy.context.collection.objects.link(c); bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if round(v.co.y / 10) != q], context='VERTS'); bm.to_mesh(c.data); bm.free(); parts.setdefault(q, []).append(c)
            bpy.data.objects.remove(o)
        else: parts.setdefault(int(k[0]), []).append(o)
    for g, _, k in CARS:
        for o in parts.get(k, []): o.location = (X[g], -10 * k, 0)
        for x in train.BOGIES[g]:
            for o in parts.get(4, []): c = o.copy(); bpy.context.collection.objects.link(c); c.location = (X[g] + x, -40, 0)
    for o in parts.get(4, []): bpy.data.objects.remove(o)
    look.scene('night', (w, w * 9 // 16), opt('--n', 24), Night); look.VIEWS.update(VIEWS)
    for s in (1, -1): box((-25, s * .74, -.07), (110, .07, .14), 'steel', .01)
    for i in range(170): box((40 - i * .62, 0, -.16), (.24, 2.5, .16), 'steel', .01)
    for m in bpy.data.materials:
        if bk and m.name[2:] in train.SETS: look.baked(m, train.PAINT, 'train'); continue
        if bk and m.name.startswith('M_'): m.name = m.name[2:]
        weather.nodes(m, 'look', paint=train.PAINT, lit=14 * (.35 if m.name == 'lampred' else 1))
    for v in [a for a in A if a in VIEWS]: look.shoot(WORK + 'train_%s%s.jpg' % ('baked_' if bk else '', v), v, 'night')
