"""Builds the dressed-body collider, its skin weights and the starting shapes for garments. Saves work/body.npz"""
import sys; sys.path.insert(0,''+__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'')
from lib import *
import numpy as np
os.makedirs(ROOT+'work',exist_ok=True)
reset()
def data(name,filt=None):
    o,arm=load(name); m=o.data
    V=np.array([o.matrix_world@v.co for v in m.vertices]); 
    m.calc_loop_triangles(); T=np.array([t.vertices for t in m.loop_triangles]); M=np.array([t.material_index for t in m.loop_triangles])
    if filt: T=T[[filt(m.materials[i].name) for i in M]]
    names=[g.name for g in o.vertex_groups]
    W=[{names[g.group]:g.weight for g in v.groups} for v in m.vertices]
    return V,T,W,arm
allV,allT,allW,n=[],[],[],0; bones={}
for nm,f in (('shirt_open_collar',None),('slacks',None),('body',None),('loafers',None),('walt_face',lambda s:'head_shader' in s)):
    V,T,W,arm=data(nm,f); allV.append(V); allT.append(T+n); allW+=W; n+=len(V)
    for b in arm.data.bones:
        if b.name not in bones: bones[b.name]=(np.array(arm.matrix_world@b.matrix_local), b.parent.name if b.parent else '')
V=np.vstack(allV);T=np.vstack(allT)
# weights go up to main bones only, so garments are not tied to face and corrective bones
MAIN=['pelvis','spine_01','spine_02','spine_03','spine_04','spine_05','neck_01','neck_02','head']+[b+s for s in('_l','_r') for b in('clavicle','upperarm','lowerarm','hand','thigh','calf','foot','ball','upperarm_twist_01','upperarm_twist_02','lowerarm_twist_01','lowerarm_twist_02','thigh_twist_01','thigh_twist_02','calf_twist_01','calf_twist_02')]
MAIN=[b for b in MAIN if b in bones]; ix={b:i for i,b in enumerate(MAIN)}
def up(b):
    while b and b not in ix: b=bones[b][1] if b in bones else ''
    return ix.get(b,0)
cache={}
W=np.zeros((len(V),len(MAIN)),np.float32)
for i,w in enumerate(allW):
    for b,x in w.items():
        if b not in cache: cache[b]=up(b)
        W[i,cache[b]]+=x
W/=W.sum(1,keepdims=True).clip(1e-6)
np.savez_compressed(ROOT+'work/body.npz',V=V,T=T,W=W,bones=np.array(MAIN),B=np.array([bones[b][0] for b in MAIN]),parent=np.array([up(bones[b][1]) if b!='pelvis' else -1 for b in MAIN]))
print(V.shape,T.shape,len(MAIN))
