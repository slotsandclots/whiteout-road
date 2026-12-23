import sys; sys.path.insert(0,'/home/claude/whiteout-road/tools/vehicles'); sys.dont_write_bytecode=True
from kit import *; import weather, look, importlib
name=sys.argv[1]; V=importlib.import_module(name)
for a in sys.argv[2:]:
    tag,keep,cam,to,lens,mode,scale=a.split(';'); bpy.ops.wm.open_mainfile(filepath=WORK+name+'.blend')
    for o in list(bpy.data.objects):
        if o.name not in keep.split(','): bpy.data.objects.remove(o)
        elif float(scale)!=1: o.data.transform(Matrix.Translation((0,0,1.5))@Matrix.Scale(float(scale),4))
    [o.data.transform(Matrix.Translation((0,0,.24))) for o in bpy.data.objects if o.name.startswith('mast')]
    look.scene(mode,(720,405),24)
    for m in bpy.data.materials: weather.nodes(m,'look',lit=0)
    look.VIEWS['z']=(eval(cam),eval(to),float(lens)); look.shoot('/tmp/pv/%s.jpg'%tag,'z',mode)
