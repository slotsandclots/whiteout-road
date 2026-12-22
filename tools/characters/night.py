"""Everybody asked for, 8 m away on snow at night: one warm light from a door at the side, cold sky. night.py <name> ...  (renders one each; join with night.sh)"""
import toby,walt; from toby import *
toby.NAMES[:]=['jacket','jackettrim','pants','boots','hat','pack']; reset()
if WHO=='walt': assemble(np.load(WORK+'jacket_sim.npz')['arms'],['jacket','jackettrim','hat','boots','pants','belt'])
else: assemble_toby(pose(POSES['arms']))
studio()
for o in list(bpy.data.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.010,.016,.030,1); light('door',(-4,1.0,1.8),(0,0,1.1),1.2,60,(1,.62,.30)); light('moon',(2,-5,6),(0,0,1),3,22,(.55,.72,1))
bpy.data.materials['floor'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.7,.74,.8,1); shot(OUT+'night.jpg',(0,0,.95),8,12,3,75,(330,560),24)
