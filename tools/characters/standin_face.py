"""An untouched face from the pack as preview, until the person's own face is made"""
from parts import *
reset(); o,arm=load(WEAR[4]); P=np.array([o.matrix_world@v.co for v in o.data.vertices]); print(P.min(0),P.max(0)); o.parent=None; o.modifiers.clear(); o.matrix_world=Matrix.Identity(4); o.data.shape_keys and o.shape_key_clear(); o.data.vertices.foreach_set('co',P.ravel()); o.data.update(); o.name='face_LOD0'; bpy.ops.wm.save_as_mainfile(filepath=WORK+'face1.blend')
