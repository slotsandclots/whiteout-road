import sys,json,math,re
REPO=__import__('os').path.abspath(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../../..'); sys.path.insert(0,REPO+'/tools/vehicles'); sys.argv=['x']+sys.argv[1:]
import os; os.environ['VEHICLE_WORK']='/tmp/vw/'
sys.dont_write_bytecode=True
from kit import *; import weather, snowplow
from mathutils import Matrix,Vector
dump,t,out,part=sys.argv[1],float(sys.argv[2]),sys.argv[3],sys.argv[4:]
bpy.ops.wm.open_mainfile(filepath='/tmp/vw/snowplow.blend')
I=json.load(open(REPO+'/data/intro_iceroad.json')); SH=json.loads(open('/tmp/shots.json').read())
def clk(k):
    if not isinstance(k,str): return k
    m=re.match(r'(\w+)(\.end)?([+-][\d.]+)?$',k); return SH[m[1]][1 if m[2] else 0]+float(m[3] or 0)
K=[(clk(k['t']),k['at'],k['rot']) for k in I['cars'][0]['keys']]
a=[k for k in K if k[0]<=t][-1]; b=([k for k in K if k[0]>t] or [a])[0]; u=(t-a[0])/((b[0]-a[0]) or 1); L=lambda p,q:[x+(y-x)*u for x,y in zip(p,q)]
at,(pi,ya,ro)=L(a[1],b[1]),L(a[2],b[2]); O=[at[0]+I['origin'][0],at[1]+I['origin'][1],at[2]+I['origin'][2]]
r=math.radians; cp,sp,cy,sy,cr,sr=[f(r(v)) for v in(pi,ya,ro) for f in(math.cos,math.sin)]
R=[[cp*cy,cp*sy,sp],[sr*sp*cy-cr*sy,sr*sp*sy+cr*cy,-sr*cp],[-(cr*sp*cy+sr*sy),cy*sr-cr*sp*sy,cr*cp]]
def loc(p): d=[p[i]-O[i] for i in range(3)]; return Vector((sum(d[i]*R[0][i] for i in range(3))/100,-sum(d[i]*R[1][i] for i in range(3))/100,sum(d[i]*R[2][i] for i in range(3))/100))
def vec(p): return Vector((sum(p[i]*R[0][i] for i in range(3))/100,-sum(p[i]*R[1][i] for i in range(3))/100,sum(p[i]*R[2][i] for i in range(3))/100))
for o in list(bpy.data.objects):
    if o.name.startswith('wheel'):
        W=snowplow.WHEELS[o.name]; x0=W[0][0]
        for x,y in W:
            for s in(1,-1):
                if (x,s)==(x0,1): continue
                c=o.copy(); bpy.context.collection.objects.link(c); c.matrix_world=Matrix.Translation((x,0,0))@Matrix.Rotation(0 if s>0 else math.pi,4,'Z')@Matrix.Translation((-x0,0,0))
for m in bpy.data.materials: weather.nodes(m,'look',lit=10)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=760,318; sc.view_settings.exposure=1.2
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.03,.045,.09,1)
mats={}
def mt(c,em):
    k=(tuple(c),em)
    if k not in mats:
        m=bpy.data.materials.new('p'); m.use_nodes=True; B=m.node_tree.nodes['Principled BSDF']; B.inputs['Base Color'].default_value=(*[min(1,v) for v in c],1); B.inputs['Roughness'].default_value=.7
        if em: B.inputs['Emission Color'].default_value=(*c,1); B.inputs['Emission Strength'].default_value=1
        mats[k]=m
    return mats[k]
bpy.ops.mesh.primitive_cube_add(); cu=bpy.context.object.data; bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14); sph=bpy.context.object.data; bpy.ops.mesh.primitive_cylinder_add(vertices=24); cy_=bpy.context.object.data
for o in [o for o in bpy.data.objects if o.data in(cu,sph,cy_)]: bpy.data.objects.remove(o)
paint=(.47,.125,.012)
for l in open(dump):
    f=l.split()
    if f[0]=='C': v=list(map(float,f[1:])); C=v
    if f[0]=='P':
        v=list(map(float,f[2:])); k=int(f[1]); c=loc(v[:3]); 
        if c.length>160: continue
        if all(abs(v[12+i]-paint[i])<.03 for i in range(3)) and abs(c.x)<8 and abs(c.y)<1.6: continue
        me=[cu,sph,cy_][min(k,2)].copy(); me.materials.clear(); me.materials.append(mt([round(q,3) for q in v[12:15]],int(v[15]))); [setattr(p,'use_smooth',k==1) for p in me.polygons]
        o=bpy.data.objects.new('q',me); bpy.context.collection.objects.link(o); X,Y,Z=[vec(v[i:i+3]) for i in(3,6,9)]; o.matrix_world=Matrix(((X.x,Y.x,Z.x,c.x),(X.y,Y.y,Z.y,c.y),(X.z,Y.z,Z.z,c.z),(0,0,0,1)))
    if f[0]=='L':
        v=list(map(float,f[2:])); c=loc(v[:3])
        if c.length>150 or v[6]<=0: continue
        sp_=f[1]=='1'; l_=bpy.data.lights.new('l','SPOT' if sp_ else 'POINT'); l_.energy=v[6]*4*math.pi/683*60*(1 if not sp_ else 1); l_.color=v[9:12]; l_.shadow_soft_size=.05
        if sp_: l_.spot_size=2*r(v[8]); l_.spot_blend=.5
        o=bpy.data.objects.new('l',l_); bpy.context.collection.objects.link(o); o.location=c
        if sp_: o.rotation_euler=vec(v[3:6]).to_track_quat('-Z','Y').to_euler()
p,q=loc(C[:3]),loc(C[3:6]); up=vec((0,0,1)).normalized(); d=(q-p).normalized(); rt=d.cross(up).normalized(); u_=rt.cross(d)
c=bpy.data.cameras.new('c'); c.angle=r(C[6]); c.clip_start=.02; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.matrix_world=Matrix(((rt.x,u_.x,-d.x,p.x),(rt.y,u_.y,-d.y,p.y),(rt.z,u_.z,-d.z,p.z),(0,0,0,1))); sc.camera=o
sc.render.filepath=out; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
