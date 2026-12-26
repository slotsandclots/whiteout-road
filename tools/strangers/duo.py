"""Several strangers beside one another in a snowy dusk. CHARACTER_WORK=... python duo.py out.jpg name[,x,y,turn[,pose]] ...   Each person is dressed in a process of their own and handed over as a blend file"""
import os,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.expanduser(os.environ.get('CHARACTER_WORK','~/character-work'))+'/'
if __name__=='__main__' and sys.argv[1]!='-dress':
    out=sys.argv[1]; P=[a.split(',') for a in sys.argv[2:]]; J=[]
    for p in P:
        J.append(subprocess.Popen([sys.executable,H+'/make.py',p[0],'duo_dress.py',p[4] if len(p)>4 else 'arms'],stdout=subprocess.DEVNULL))
        if len(J)%4==0: [j.wait() for j in J]
    [j.wait() for j in J]
    import bpy,math,random; from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; n=len(P)
    for i,p in enumerate(P):
        with bpy.data.libraries.load(W+p[0]+'/work/dressed.blend') as (a,b): b.objects=a.objects
        x,y,t=[float(q) for q in p[1:4]] if len(p)>3 else ((i-(n-1)/2)*.78,0,((i-(n-1)/2)*-7)); e=bpy.data.objects.new(p[0],None); sc.collection.objects.link(e)
        for o in b.objects: sc.collection.objects.link(o); o.parent=e
        e.location=(x,y,0); e.rotation_euler=(0,0,math.radians(t))
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=300,y_subdivisions=300,size=24,location=(0,4,-.035)); g=bpy.context.object; r=random.Random(3)
    from mathutils import noise
    for v in g.data.vertices: v.co.z=.05*noise.noise(v.co*.8)+.018*noise.noise(v.co*3.1)+max(0,v.co.y-1)*.05*(1+noise.noise(v.co*.5))-.01
    g.data.polygons.foreach_set('use_smooth',[1]*len(g.data.polygons)); m=bpy.data.materials.new('snow'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.75,.78,.83,1); b.inputs['Roughness'].default_value=.75; g.data.materials.append(m)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.075,.105,.16,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
    def light(loc,to,size,e,col): l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    k=max(1,n/2); light((-2.4*k**.5,-3.6,2.4),(0,0,1.2),1.1,170*k,(1,.80,.58)); light((2.6*k**.5,2.6,2.6),(0,0,1.3),1.0,200*k,(.62,.78,1)); light((3,-3.4,1.6),(0,0,1.1),2.4,45*k,(.75,.86,1))
    s=float(os.environ.get('SCALE',1)); wd=max(.95,n*.78+.25); z0,z1=[float(q) for q in os.environ.get('ZOOM','-.08,1.93').split(',')]; h=z1-z0; ratio=wd/h; H_=int(1000*s); d=6.5; c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; c.lens=c.sensor_height*d/h; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); t=Vector((0,0,(z0+z1)/2)); o.location=t+Vector((0,-d,.10)); o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler(); sc.camera=o
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SAMPLES',24)); sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=int(H_*ratio),H_; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=92; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
