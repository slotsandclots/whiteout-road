import sys; sys.path.insert(0,'/home/claude/whiteout-road/tools/vehicles')
import look, weather, snow_trees as st, snow_shapes as ss, hearse as V
from kit import *
mode=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=WORK+'hearse_baked.blend'); MATS.clear()
for o in bpy.data.objects: co=np.array([o.matrix_world@v.co for v in o.data.vertices]); print(o.name,co.min(0).round(2),co.max(0).round(2))
bpy.data.objects.remove(bpy.data.objects['SM_Hearse_Snow']); car=list(bpy.data.objects); b=[o for o in car if 'ody' in o.name][0]
bv=np.array([v.co for v in b.data.vertices])
for x in np.arange(-3,3.3,.3): q=bv[(abs(bv[:,0]-x)<.12)&(abs(bv[:,1])<.5)]; print(round(x,1), q[:,2].max().round(2) if len(q) else None, end='; ')
weather.use(V)
for m in list(bpy.data.materials):
    if m.name[2:] in V.SETS: look.baked(m, V.PAINT, 'hearse')
    else:
        if m.name.startswith('M_'): m.name=m.name[2:]
        weather.nodes(m,'look',paint=V.PAINT,lit={'day':.6,'night':14}[mode]*(.35 if m.name=='lampred' else 1))
class W: FLAT=False; GROUND=-99; LAMPS=[]; GLOW=[]; CABIN=(0,0,-50)
def app(name):
    with bpy.data.libraries.load(WORK+'snow_shapes_baked.blend') as (a,bb): bb.objects=[n for n in a.objects if n==name]
    o=bb.objects[0]; o.data.transform(Matrix.Translation(ss.MOVE[name])); return o
C={}
def put(name,at,yaw=0,s=(1,1,1)):
    if name not in C: C[name]=app(name)
    o=C[name].copy(); bpy.context.collection.objects.link(o); o.matrix_world=Matrix.Translation(at)@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Diagonal((*s,1)); return o
exec(open('/root/vehicle-work/place.py').read())
st.shade(); T={n:st.tree(n) for n in st.TREES}
for o in T.values(): o.location.z=-60
R=np.random.default_rng(5)
for i in range(60):
    x,y=R.uniform(-22,24),R.choice([-1,1])*R.uniform(7,22)
    if y>0: y+=26
    c=T[R.choice(list(T),p=(.3,.25,.15,.22,.08))].copy(); bpy.context.collection.objects.link(c); s=R.uniform(.7,1.05); c.location=(x,y,0); c.scale=(s,s*R.choice((1,-1)),s); c.rotation_euler.z=R.uniform(-.26,.26)
look.scene(mode,(1600,900),40,W); st.sun(mode)
for m in bpy.data.materials:
    if m.name.split('.')[0] in('snow','M_snow'): m.name='snow'; weather.nodes(m,'look'); continue
    if m.name[2:] in ss.SETS: look.baked(m, ss.PAINT,'x')
bpy.context.scene.cycles.transparent_max_bounces=24
look.VIEWS.update({'car':((7.6,5.2,1.5),(.6,-.4,.75),30),'side':((-6.5,6.2,1.7),(0,-1,.7),28)})
if mode=='night': bpy.context.scene.view_settings.exposure=1
for v in sys.argv[2:]: look.shoot(WORK+'scene_%s_%s.jpg'%(mode,v),v,mode)
