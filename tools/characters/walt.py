"""Puts Walt together in Blender and photographs him in the arms-down pose."""
from pieces import *
def skinmat():
    m=bpy.data.materials.new('skinP'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.5; b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.010,.004,.002); b.inputs['Subsurface Scale'].default_value=1
    g=n.nodes.new('ShaderNodeNewGeometry'); a=n.nodes.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=38; a.inputs['Detail'].default_value=8; r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.40,.19,.13,1); r.color_ramp.elements[1].color=(.60,.36,.27,1); 
    if WHO=='mara': r.color_ramp.elements[0].color=(.115,.052,.030,1); r.color_ramp.elements[1].color=(.190,.095,.058,1)
    r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
    n.links.new(g.outputs['Position'],a.inputs[0]); n.links.new(a.outputs[0],r.inputs[0]); n.links.new(r.outputs[0],b.inputs['Base Color'])
    q=n.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=900; q.inputs['Detail'].default_value=3; u=n.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.18; u.inputs['Distance'].default_value=.0006; n.links.new(g.outputs['Position'],q.inputs[0]); n.links.new(q.outputs[0],u.inputs['Height']); n.links.new(u.outputs[0],b.inputs['Normal']); return m
def eyemat(cx):
    m=bpy.data.materials.new('eyeP'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.06
    g=n.nodes.new('ShaderNodeNewGeometry'); v=n.nodes.new('ShaderNodeVectorMath'); v.operation='SUBTRACT'; v.inputs[1].default_value=cx; n.links.new(g.outputs['Position'],v.inputs[0]); s=n.nodes.new('ShaderNodeSeparateXYZ'); n.links.new(v.outputs[0],s.inputs[0])
    c=n.nodes.new('ShaderNodeCombineXYZ'); n.links.new(s.outputs[0],c.inputs[0]); n.links.new(s.outputs[2],c.inputs[2]); l=n.nodes.new('ShaderNodeVectorMath'); l.operation='LENGTH'; n.links.new(c.outputs[0],l.inputs[0]); r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='LINEAR'
    e=r.color_ramp.elements; e[0].position=.0021; e[0].color=(.004,.004,.004,1); e[1].position=.0026; e[1].color=(.12,.17,.20,1)
    BR=WHO in('vivian','mara','toby')
    if BR: e[1].color=(.030,.013,.006,1)
    for p,co in((.0052,(.075,.034,.015,1) if BR else (.16,.24,.29,1)),(.0062,(.04,.05,.06,1)),(.0068,(.62,.56,.52,1))): x=e.new(p); x.color=co
    n.links.new(l.outputs['Value'],r.inputs[0]); n.links.new(r.outputs[0],b.inputs['Base Color']); return m
def plaid():
    m=bpy.data.materials.new('plaidP'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.95; 
    g=n.nodes.new('ShaderNodeNewGeometry'); x=n.nodes.new('ShaderNodeSeparateXYZ'); n.links.new(g.outputs['Position'],x.inputs[0]); s=[]
    for k in(0,2):
        w=n.nodes.new('ShaderNodeMath'); w.operation='PINGPONG'; w.inputs[1].default_value=.021; n.links.new(x.outputs[k],w.inputs[0]); c=n.nodes.new('ShaderNodeMath'); c.operation='GREATER_THAN'; c.inputs[1].default_value=.0115; n.links.new(w.outputs[0],c.inputs[0]); s.append(c)
    a=n.nodes.new('ShaderNodeMath'); a.operation='ADD'; n.links.new(s[0].outputs[0],a.inputs[0]); n.links.new(s[1].outputs[0],a.inputs[1]); d=n.nodes.new('ShaderNodeMath'); d.operation='DIVIDE'; d.inputs[1].default_value=2; n.links.new(a.outputs[0],d.inputs[0]); r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.20,.016,.012,1); r.color_ramp.elements[1].color=(.010,.008,.010,1); q=r.color_ramp.elements.new(.5); q.color=(.060,.008,.008,1); n.links.new(d.outputs[0],r.inputs[0]); n.links.new(r.outputs[0],b.inputs['Base Color']); return m
def add_face(M=None,hair=True):
    with bpy.data.libraries.load(WORK+'face1.blend') as (a,b): b.objects=[x for x in a.objects if 'LOD0' in x]
    o=b.objects[0]; bpy.context.collection.objects.link(o); mw=np.array(o.matrix_world) if o.parent is None else np.eye(4)
    P=coords(o); s=.01 if np.abs(P).max()>10 else 1; o.parent=None; o.modifiers.clear(); L=P*s
    if L[:,2].max()<1: L=np.c_[L[:,0],-L[:,2],L[:,1]]
    if L[np.argmin(np.abs(L[:,2]-1.655)+0),1]>9: pass
    hs={'toby':1.13}.get(WHO)
    if hs:                 # the game does the same with "head" in the recipe
        M=np.stack([np.eye(4)]*len(BN)) if M is None else np.array(M).copy(); c_=B[bi('head')][:3,3]; Z_=np.eye(4); Z_[:3,:3]*=hs; Z_[:3,3]=c_*(1-hs); M[bi('head')]=M[bi('head')]@Z_
    if M is not None: L=skin(L,smooth_weights(L,12,.02),M)
    o.matrix_world=Matrix.Identity(4); o.data.vertices.foreach_set('co',L.ravel()); sk=skinmat(); own=os.path.exists(TEX+'T_%s_Skin_D.png'%WHO.title())
    def eye(k): q=L[np.unique([v for p in o.data.polygons if k in o.data.materials[p.material_index].name for v in p.vertices])]; f=q[q[:,1]<q[:,1].min()+.0015].mean(0); return eyemat((float(f[0]),float(f[1]),float(f[2])))
    el_,er_=eye('eyeLeft'),eye('eyeRight'); hid=bpy.data.materials.new('hid'); hid.use_nodes=True; t=hid.node_tree.nodes.new('ShaderNodeBsdfTransparent'); hid.node_tree.links.new(t.outputs[0],hid.node_tree.nodes['Material Output'].inputs[0])
    for i,x in enumerate(o.data.materials):
        k=x.name; o.data.materials[i]=tmat(k) if k.endswith('_Hair') else el_ if 'eyeLeft' in k else er_ if 'eyeRight' in k else tmat('M_%s_Skin'%WHO.title()) if own and 'head_shader' in k else mat('teeth',(.6,.5,.38),.3) if 'teeth' in k else hid if any(q in k for q in('saliva','eyeshell','eyeEdge','Hide','eyelash')) else sk
    return o,L
def shirt_faces():
    """the part of the shirt that shows: collar, front strip and the last bit of the sleeves"""
    c=V[T].mean(1); x=np.abs(c[:,0]); E1,H_=B[bi('lowerarm_l')][:3,3],B[bi('hand_l')][:3,3]; t=(np.c_[x,c[:,1:]]-E1)@(H_-E1)/((H_-E1)@(H_-E1))
    S_=np.load(WORK+'shirt.npz')['drop']; low=S_[np.minimum(T,9180)].all(1)
    return T[(T<9181).all(1)&~low&(((c[:,1]<.02)&(x<.125))|((x<.115)&(c[:,2]>1.50))|((x>.33)&(t>.74)))]
def assemble(M,parts):
    n0=9181; n1=n0+13143; hands=n1+10640
    S_=np.load(WORK+'shirt.npz'); VV=V.copy(); VV[:9181]=S_['P']; q=VV if M is None else skin(VV,smooth_weights(V,12,.02),M)
    tt=shirt_faces(); o=obj('shirt',q,tt); o.data.materials.append(plaid()); o.data.polygons.foreach_set('use_smooth',[1]*len(tt))
    tt=T[((T>=n1)&(T<hands)).all(1)]; o=obj('hands',q,tt); o.data.materials.append(skinmat()); o.data.polygons.foreach_set('use_smooth',[1]*len(tt))
    if 'pants' not in parts: tt=T[((T>=n0)&(T<n1)).all(1)]; o=obj('sl',q,tt); o.data.materials.append(mat('p',(.03,.035,.05))); o.data.polygons.foreach_set('use_smooth',[1]*len(tt))
    f=add_face(M); [part(p,M) for p in parts]; return f
VIEWS={'waist':((0,-.1,1.05),1.3,0,0,(900,700),70),'waistq':((0,-.1,1.05),1.3,35,8,(900,700),70),'hip':((.1,0,1.05),1.5,75,0,(800,800),70),'hipr':((-.1,0,1.05),1.5,-60,0,(800,800),70),'full':((0,0,.92),3.6,25,3,(560,900),60),'front':((0,0,1.25),2.3,0,0,(620,800),70),'q':((0,0,1.62),1.05,25,2,(800,800),85),'face':((0,0,1.65),.95,0,0,(800,800),85),'side':((0,0,1.62),1.05,80,2,(700,800),85),'back':((0,0,.95),4.0,200,5,(560,900),50),'boots':((0,-.03,.20),1.3,30,18,(800,700),70)}
if __name__=='__main__':
    from PIL import Image
    reset(); arms=np.load(WORK+'jacket_sim.npz')['arms']; parts=[p for p in('jacket','jackettrim','hat','boots','pants','belt') if os.path.exists(WORK+'part_%s.npz'%p)]
    o,L=assemble(arms,parts); print('face box',L.min(0),L.max(0)); studio()
    im=[]
    for v in sys.argv[1].split(','): t,d,a,e,rs,ln=VIEWS[v]; shot(OUT+'w_%s.jpg'%v,t,d,a,e,ln,rs,24); im.append(Image.open(OUT+'w_%s.jpg'%v))
    H=800; im=[i.resize((i.width*H//i.height,H)) for i in im]; O=Image.new('RGB',(sum(i.width for i in im),H)); x=0
    for i in im: O.paste(i,(x,0)); x+=i.width
    O.save(OUT+'walt.jpg')
