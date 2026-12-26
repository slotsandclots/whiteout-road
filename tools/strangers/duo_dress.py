"""Used by duo.py: puts one stranger's clothes on in a pose and saves them as work/dressed.blend"""
from look import *
reset(); assemble_toby(pose(POSES[sys.argv[1]]))
for m in bpy.data.materials:          # patterns go by the place on the person, not in the picture, so that somebody can be moved
    if m.use_nodes:
        for l in [l for l in m.node_tree.links if l.from_node.type=='NEW_GEOMETRY' and l.from_socket.name=='Position']: t=m.node_tree.nodes.new('ShaderNodeTexCoord'); m.node_tree.links.new(t.outputs['Object'],l.to_socket)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=WORK+'dressed.blend',compress=False)
