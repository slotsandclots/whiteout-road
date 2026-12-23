from parts import *
import sys,face_sculpt
def tmat(name,double=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; s=name[2:]
    def img(k,cs): t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TEX+'T_%s_%s.png'%(s,k)); t.image.colorspace_settings.name=cs; return t
    n.links.new(img('D','sRGB').outputs[0],b.inputs['Base Color']); o=img('ORM','Non-Color'); sp=n.nodes.new('ShaderNodeSeparateColor'); n.links.new(o.outputs[0],sp.inputs[0]); n.links.new(sp.outputs[1],b.inputs['Roughness']); n.links.new(sp.outputs[2],b.inputs['Metallic'])
    q=n.nodes.new('ShaderNodeNormalMap'); n.links.new(img('N','Non-Color').outputs[0],q.inputs['Color']); n.links.new(q.outputs[0],b.inputs['Normal'])
    return m
def bends(M):
    """how far each thigh is bent forward, 0 to 1: the game blends into the seated shape by the same rule"""
    dn=M[bi('spine_01')][:3,:3]@np.array([0,0,-1.]); fw=M[bi('spine_01')][:3,:3]@np.array([0,-1.,0]); out=[]
    for s in('_l','_r'): d=M[bi('thigh'+s)][:3,:3]@np.array([0,0,-1.]); out.append(float(np.clip((math.degrees(math.atan2(d@fw,d@dn))-12)/66,0,1)))
    return np.array(out)
def part(name,M=None):
    Z=np.load(WORK+'part_%s.npz'%name); P=Z['P']; P=P+(Z['sit']*bends(M)[:,None,None]).sum(0) if M is not None and 'sit' in Z else P; P=P if M is None else skin(P,Z['W'],M); F=[tuple(dict.fromkeys(f)) for f in Z['F'].tolist()]
    o=obj(name,P,F); u=o.data.uv_layers.new(name='DiffuseUV'); u.data.foreach_set('uv',Z['uv'].astype(np.float32).ravel()); o.data.materials.append(tmat(str(Z['mat']))); o.data.polygons.foreach_set('use_smooth',[1]*len(o.data.polygons)); return o
def body(M,skip_z=9):
    q=V if M is None else skin(V,smooth_weights(V,12,.02),M); b=obj('b',q,T); b.data.materials.append(mat('b',(.30,.05,.05))); b.data.polygons.foreach_set('use_smooth',[1]*len(b.data.polygons)); return b
if __name__=='__main__':
    reset(); arms=np.load(WORK+'jacket_sim.npz')['arms']; body(arms)
    for p in sys.argv[1].split(','): part(p,arms)
    studio(); vs=[((0,0,1.25),2.3,0,0),((0,0,1.25),2.3,40,5),((0,0,1.25),2.3,180,0),((0,0,1.55),1.2,25,5)]
    from PIL import Image; im=[]
    for i,(t,d,a,e) in enumerate(vs): shot(OUT+'k%d.jpg'%i,t,d,a,e,70,(500,680),20); im.append(Image.open(OUT+'k%d.jpg'%i))
    O=Image.new('RGB',(2000,680)); [O.paste(x,(500*i,0)) for i,x in enumerate(im)]; O.save(OUT+'kv.jpg')
