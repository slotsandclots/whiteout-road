"""Shows a face while it feels and talks, moved by the same rig as in the game: show(kind, controls, picture), kind is pack (the untouched head), new (only the reshaping) or own. FACE_DNA: the pack's head mesh (uasset), whose rig is used."""
from walt import *
import json
from dna import Dna
def world(T,R,par):
    G=[]
    for t,r,p in zip(T,R,par):
        a,b,c=np.radians(r); X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]); M=np.eye(4); M[:3,:3]=Z@Y@X; M[:3,3]=t; G.append(M if p==len(G) else G[p]@M)
    return np.array(G)
def bones(d,ctrl):
    """skin matrices in the space of the scan, centimetres"""
    x=d.deltas(ctrl); A=world(d.T,d.R,d.parent); T,R=d.T+x[:,:3],d.R+x[:,3:6]; B_=[]
    for k,p in enumerate(d.parent):
        L=world(T[k:k+1],R[k:k+1],[0])[0]; L[:3,:3]=L[:3,:3]*(1+x[k,6:9]); B_.append(L if p==k else B_[p]@L)
    return A,np.array(B_)@np.linalg.inv(A)
def similarity(a,b):
    ca,cb=a.mean(0),b.mean(0); U,S,Vt=np.linalg.svd((a-ca).T@(b-cb)); D_=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))]); R_=Vt.T@D_@U.T; s=np.trace(np.diag(S)@D_)/((a-ca)**2).sum(); M=np.eye(4); M[:3,:3]=s*R_; M[:3,3]=cb-s*R_@ca; return M
YUP=np.array([[.01,0,0,0],[0,0,-.01,0],[0,.01,0,0],[0,0,0,1]])
def show(kind,ctrl,path,views=((0,0),),tex=True,fix=None):
    reset(); d=RIG
    A,S=bones(d,ctrl); S=YUP@S@np.linalg.inv(YUP)
    if kind in('pack','new'):
        bpy.ops.import_scene.fbx(filepath=SRC+WEAR[4]+'.fbx'); o=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.endswith('LOD0')); active(o); mw=np.array(o.matrix_world)
        if o.data.shape_keys: o.shape_key_clear()
        for x in [x for x in bpy.data.objects if x is not o]: bpy.data.objects.remove(x)
    else:
        with bpy.data.libraries.load(WORK+'face1.blend') as (a,b): b.objects=[x for x in a.objects if 'LOD0' in x]
        o=b.objects[0]; bpy.context.collection.objects.link(o); mw=np.array(o.matrix_world) if o.parent is None else np.eye(4)
    P=coords(o); L=P@mw[:3,:3].T+mw[:3,3]
    if np.abs(L).max()>10: L=L*.01
    if L[:,2].max()<1: L=np.c_[L[:,0],-L[:,2],L[:,1]]
    if kind=='new':
        import importlib; tf=importlib.import_module(WHO+'_face'); L=tf.whole(L,[tuple(p.vertices) for p in o.data.polygons],[m.name for m in o.data.materials],[p.material_index for p in o.data.polygons])
    ix={n:i for i,n in enumerate(d.joint)}; g=[ix.get(x.name,-1) for x in o.vertex_groups]; I=[];J=[];W_=[]
    for v in o.data.vertices:
        for q in v.groups:
            if g[q.group]>=0 and q.weight>0: I.append(v.index);J.append(g[q.group]);W_.append(q.weight)
    from scipy.sparse import csr_matrix
    w=csr_matrix((W_,(I,J)),(len(L),len(d.joint))); s=np.asarray(w.sum(1)).ravel(); K=S if fix is None else fix(d,S,A,L,w)
    X=np.einsum('vij,vj->vi',np.asarray(w@K.reshape(len(K),16)).reshape(-1,4,4)/np.maximum(s,1e-9)[:,None,None],np.c_[L,np.ones(len(L))])[:,:3]; X[s==0]=L[s==0]
    o.parent=None; o.modifiers.clear(); o.matrix_world=Matrix.Identity(4); o.data.vertices.foreach_set('co',X.ravel()); sk=skinmat(); own=kind!='pack' and WHO=='toby' and os.path.exists(TEX+'T_%s_Skin_D.png'%WHO.title())
    hid=bpy.data.materials.new('hid'); hid.use_nodes=True; t=hid.node_tree.nodes.new('ShaderNodeBsdfTransparent'); hid.node_tree.links.new(t.outputs[0],hid.node_tree.nodes['Material Output'].inputs[0])
    def eye(k):
        i=np.unique([v for p in o.data.polygons if k in o.data.materials[p.material_index].name for v in p.vertices]); f=i[L[i,1]<L[i,1].min()+.0015]; f=X[f].mean(0); return eyemat(tuple(map(float,f)))
    el_,er_=eye('eyeLeft'),eye('eyeRight')
    for i,x in enumerate(o.data.materials):
        k=x.name; o.data.materials[i]=tmat(k) if k.endswith('_Hair') else el_ if 'eyeLeft' in k else er_ if 'eyeRight' in k else tmat('M_%s_Skin'%WHO.title()) if own and 'head_shader' in k else mat('teeth',(.6,.5,.38),.3) if 'teeth' in k else hid if any(q in k for q in('saliva','eyeshell','eyeEdge','Hide','eyelash')) else sk
    studio(); out=[]; c=(0,-.03,1.675) if WHO in('walt','dale','toby') else (0,-.03,1.565)
    for az,el in views: shot(path,(0,-.03,c[2]-ZOFF),CLOSE,az,el,70,(420,480),12); from PIL import Image; out.append(Image.open(path).copy())
    return out
CLOSE,ZOFF=.62,.02
RIG=Dna(os.environ['FACE_DNA'],45000)
def sheet_(rows,path):
    from PIL import Image
    w,h=rows[0][0].size; O=Image.new('RGB',(w*len(rows[0]),h*len(rows))); [O.paste(i,(w*x,h*y)) for y,r in enumerate(rows) for x,i in enumerate(r)]; O.save(path,quality=88)
CLIP=os.environ.get('FACE_CLIP','')          # a mood as {control: values every half second}, read from one of the pack's facial clips
MOOD=json.load(open(CLIP)) if CLIP else {}
def mood(t,mouth=0,k=1.): 
    c={n:v[int(t*2)]*k for n,v in MOOD.items()}; add=lambda n,v:c.__setitem__(n,min(1,c.get(n,0)+v))
    if mouth:
        add('jawOpen',.5*mouth); [add('mouthLowerLipDepress'+s,.42*mouth) for s in 'LR']; [add('mouthUpperLipRaise'+s,.2*mouth) for s in 'LR']; [add('browRaiseIn'+s,.16*mouth) for s in 'LR']
    return c
