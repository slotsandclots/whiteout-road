"""The second shape of a coat, for bent legs: the skirt is dropped over a seated body on a seat, with cloth simulation. The result is kept as what has to be added to the coat before the bones move it ("Sit_L", "Sit_R" in the export), so one coat both hangs and sits."""
from parts import *
SITTING={'upperarm_l':((0,1,0),28),'upperarm_r':((0,1,0),-28),'lowerarm_l':((0,1,0),-4),'lowerarm_r':((0,1,0),4),'thigh_l':((1,0,0),-82),'thigh_r':((1,0,0),-82),'calf_l':((1,0,0),80),'calf_r':((1,0,0),80)}
def drape(c,stiff=1.2,frames=56):
    """c: a finished Coat. Returns the seated body matrices and how far every point of the coat moves away from where the bones alone would put it"""
    import time; t0=time.time(); f_=WORK+'seat.npz'; M=pose(SITTING); base=skin(c.R,c.w,c.arms,True); L=skin(base,c.w,M)
    if os.path.exists(f_):
        z=np.load(f_)
        if z['R'].shape==c.R.shape and np.abs(z['R']-c.R).max()<1e-5 and np.abs(z['w']-c.w).max()<1e-5: return M,z['D']
    BV=skin(V,smooth_weights(V,12,.02),M); hip=B[bi('thigh_l')][:3,3]; keep=(V[:,2]<1.25)&(np.abs(V[:,0])<.34); tk=keep[T].all(1); lo=BV[keep].min(0)-.05; hi=BV[keep].max(0)+.05
    Q=[sample(BV,T[tk])]; pf=WORK+'part_pants.npz'
    if os.path.exists(pf): z=np.load(pf); p=skin(z['P'],z['W'],M); t,_=tris([tuple(dict.fromkeys(f)) for f in z['F'].tolist()]); Q.append(sample(p,t))          # the coat lies on the trousers, not on the skin
    CP,CF=shell(np.vstack(Q),lo,hi,.010,lambda G:np.full(G.shape[:3],.007),None,.7,True); b=obj('body',CP,CF); b.modifiers.new('c','COLLISION')
    th=keep&(V[:,2]>.62)&(V[:,2]<hip[2]+.05); top=np.percentile(BV[th&(BV[:,1]>-.36)][:,2],.5)-.024; back=np.percentile(BV[(V[:,2]>.95)&(V[:,2]<1.1)&(np.abs(V[:,0])<.12)][:,1],99.5)+.045; print('seat',top.round(3),'back',back.round(3))
    # the seat comes up from below and the backrest from behind, both to where the body rests on them
    def slab(n,x,y,z): 
        P=np.array([(a,b_,c_) for a in x for b_ in y for c_ in z]); return obj(n,P,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    s=slab('seat',(-.6,.6),(-.44,.7),(top-.12,top)); s.location.z=-.16; s.keyframe_insert('location',frame=1); s.location.z=0; s.keyframe_insert('location',frame=22)
    r=slab('rest',(-.6,.6),(back,back+.12),(top-.1,top+.8)); r.location.y=.16; r.keyframe_insert('location',frame=1); r.location.y=0; r.keyframe_insert('location',frame=22)
    for q in(s,r): q.modifiers.new('c','COLLISION')
    for q in(b,s,r): q.collision.thickness_outer=.003; q.collision.thickness_inner=.02; q.collision.cloth_friction=8
    o=obj('coat',L,[tuple(f) for f in c.F]); o.shape_key_add(name='Basis'); k=o.shape_key_add(name='rest'); k.data.foreach_set('co',c.R.ravel())
    aw=c.w[:,[i for i,b_ in enumerate(BN) if b_.startswith(('upperarm','lowerarm','hand','clavicle'))]].sum(1); pin=np.maximum(np.clip((c.A[:,2]-hip[2]-.03)/.10,0,1),np.clip(aw*4-.4,0,1)); g=o.vertex_groups.new(name='pin'); [g.add([int(i)],float(pin[i]),'REPLACE') for i in np.nonzero(pin>0)[0]]
    m=o.modifiers.new('cl','CLOTH'); q=m.settings; q.quality=7; q.mass=.45; q.tension_stiffness=22; q.compression_stiffness=14; q.shear_stiffness=6; q.bending_stiffness=stiff; q.bending_model='ANGULAR'; q.air_damping=3; q.tension_damping=8; q.compression_damping=8; q.vertex_group_mass='pin'; q.pin_stiffness=8; q.rest_shape_key=k
    n=m.collision_settings; n.collision_quality=4; n.distance_min=.004; n.use_self_collision=True; n.self_distance_min=.004; m.point_cache.frame_end=frames; sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,frames
    for i in range(1,frames+1): sc.frame_set(i)
    S=evaluated(o); D_=S-L; D_*=(1-pin)[:,None]; print('seated',round(time.time()-t0,1),'s, moved at most',np.abs(D_).max().round(3)); assert np.abs(D_).max()<.45
    for q in(b,s,r,o): bpy.data.objects.remove(q)
    D_=np.stack([lap(D_[:,[i]]*[1,0,0],c.F,5,.5)[0][:,0] for i in range(3)],1); np.savez_compressed(f_,R=c.R,w=c.w,D=D_); return M,D_
def shapes(c,drape_,P,w,rest):
    """for points P worn on the coat (arms down, weights w; rest: the same in the A-pose): the two shapes to store"""
    M,D_=drape_; d,i=cKDTree(c.R).query(P,4); g=1/(d+.0008); g/=g.sum(1,keepdims=True); mv=(D_[i]*g[...,None]).sum(1); X=skin(skin(rest,w,M)+mv,w,M,True)-rest; h=np.clip(.5+P[:,0]/.30,0,1); h=(h*h*(3-2*h))[:,None]; return np.stack([X*h,X*(1-h)])
