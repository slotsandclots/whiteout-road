import sys; sys.path.insert(0,''+__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'')
from lib import *
import numpy as np, bmesh
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes, label
D=np.load(ROOT+'work/body.npz'); V,T,W=D['V'],D['T'],D['W']; BN=list(D['bones']); B=D['B']; PAR=D['parent']
bi=lambda n:BN.index(n)
def sample(V,T,step=.006):
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    n=np.maximum(1,(ar/step**2).astype(int)); idx=np.repeat(np.arange(len(T)),n); r=np.random.default_rng(1).random((len(idx),2)); s=np.sqrt(r[:,:1]); t=r[:,1:]
    return np.vstack([V[np.unique(T)],(1-s)*a[idx]+s*(1-t)*b[idx]+s*t*c[idx]])
def smooth_weights(P,k=24,s=.03,tree=None,w=None):
    tree=tree or cKDTree(V); w=W if w is None else w
    d,i=tree.query(P,k); g=np.exp(-(d-d[:,:1])**2/(2*s*s))+1e-6; r=(w[i]*g[...,None]).sum(1); return r/r.sum(1,keepdims=True)
def chain(name):
    """bones moved by name"""
    root=bi(name); out=[]
    for i in range(len(BN)):
        j=i
        while j!=-1 and j!=root: j=PAR[j]
        if j==root: out.append(i)
    return out
def pose(rots):
    """rots: {bone:(axis,deg)} in world axes about the bone head -> per-bone 4x4"""
    M=np.tile(np.eye(4),(len(BN),1,1))
    for b,(ax,deg) in rots.items():
        p=B[bi(b)][:3,3]; p4=M[bi(b)]@np.append(p,1)
        R=np.array(Matrix.Translation(p4[:3])@Matrix.Rotation(math.radians(deg),4,Vector(ax))@Matrix.Translation(-p4[:3]))
        for i in chain(b): M[i]=R@M[i]
    return M
def skin(P,w,M,inv=False):
    L=np.einsum('vb,bij->vij',w,M)
    if inv: L=np.linalg.inv(L)
    return np.einsum('vij,vj->vi',L,np.c_[P,np.ones(len(P))])[:,:3]
def obj(name,P,F):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(p) for p in P],[],[tuple(int(i) for i in f) for f in F]); m.update()
    o=bpy.data.objects.new(name,m); bpy.context.collection.objects.link(o); return o
def active(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def coords(o):
    a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def evaluated(o):
    dg=bpy.context.evaluated_depsgraph_get(); m=o.evaluated_get(dg).to_mesh(); a=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',a); return a.reshape(-1,3).copy()
def shell(points,lo,hi,h,offs,hang=None,sm=1.0,solid=False):
    """outer surface at distance offs(x,y,z) from the points"""
    ax=[np.arange(lo[i],hi[i],h) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    d=cKDTree(points).query(G.reshape(-1,3),workers=-1)[0].reshape(G.shape[:3])
    if hang is not None: d=hang(d,G,h)
    f=gaussian_filter(d-offs(G),sm)
    if solid:                                                         # tubes open at the ends become solid
        from scipy.ndimage import binary_fill_holes
        for k in range(f.shape[2]): m=f[:,:,k]<0; f[:,:,k]=np.where(binary_fill_holes(m)&~m,-1e-3,f[:,:,k])
    out=label(f>0,connectivity=1); outside=out==out[0,0,-1]     # everything not reachable from outside is filled
    f=np.where(outside,np.maximum(f,1e-4),np.minimum(f,-1e-4)*1.0)
    P,F,_,_=marching_cubes(f,0,spacing=(h,)*3); P=P+np.array(lo)
    vol=np.einsum('ij,ij->i',P[F[:,0]],np.cross(P[F[:,1]],P[F[:,2]])).sum()
    return P,(F if vol>0 else F[:,::-1])
