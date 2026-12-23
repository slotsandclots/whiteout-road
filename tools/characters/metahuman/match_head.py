"""Run in Blender: pairs one of our heads with the standard MetaHuman head by texture layout, and writes its points in MetaHuman order.
blender -b --factory-startup -P match_head.py -- Toby C:/some/folder/head_Toby.json"""
import sys,bpy,numpy as np,json
sys.dont_write_bytecode=True
sys.path.insert(0,'F:/Whiteout Road/tools/characters')
import dna as D
from mathutils.kdtree import KDTree
NAME,OUT=sys.argv[sys.argv.index('--')+1:][:2]
b=open('C:/Users/P/Epic Games/UE_5.9/Engine/Plugins/MetaHuman/MetaHumanCoreTechLib/Content/ArchetypeDNA/SKM_Face.dna','rb').read()
i=b.find(b'DNA\0\2'); r=D.R(b,i+3); r.u16(); r.u16(); tab={}
for _ in range(r.u32()):
    k=b[r.p:r.p+4].decode('latin1'); r.p+=4; v=(r.u16(),r.u16()); tab[k]=(v,r.u32(),r.u32())
print(tab)
base=i+[v for k,v in tab.items() if k.startswith('geo')][0][1]; ok=None
for skip in (4,0,8):
    try:
        r.p=base; n=r.u32(); r.p+=skip
        P=np.c_[r.arr('>f4'),r.arr('>f4'),r.arr('>f4')]; T=np.c_[r.arr('>f4'),r.arr('>f4')]; N=[r.arr('>f4') for _ in range(3)]
        L=[r.arr('>u4') for _ in range(3)]
        print('skip',skip,n,P.shape,T.shape,[len(x) for x in L],[int(x.max()) for x in L])
        if 20000<len(P)<30000: ok=(n,P,T,L); break
    except Exception as e: print(skip,repr(e)[:90],[hex(x) for x in np.frombuffer(b,'>u4',6,base)])
n,P,T,L=ok
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath='F:/Whiteout Road/_blender/import/SK_'+NAME+'_Face.fbx')
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices)); me=o.data
names=[m.name for m in me.materials]; print(o.name,names,len(me.vertices))
h=[k for k,m in enumerate(names) if 'head_shader' in m][0]
nl=len(me.loops); vi=np.empty(nl,int); me.loops.foreach_get('vertex_index',vi); uv=np.empty(nl*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); M=np.array(o.matrix_world); co=co@M[:3,:3].T+M[:3,3]
keep=np.zeros(nl,bool)
for p in me.polygons:
    if p.material_index==h: keep[p.loop_start:p.loop_start+p.loop_total]=True
vi,uv=vi[keep],uv[keep]; pos=co[vi]; print('old head points',len(np.unique(vi)),pos.min(0),pos.max(0))
sc=100 if pos[:,2].max()<10 else 1
U=np.c_[pos[:,0],-pos[:,1],pos[:,2]]*sc      # x, forward, up in cm
A=np.c_[P[:,0],P[:,2],P[:,1]]
print('standard head',A.min(0),A.max(0),'old',U.min(0),U.max(0))
best=None
for flip in (0,1):
    q=uv.copy(); 
    if flip: q[:,1]=1-q[:,1]
    kd=KDTree(len(q)); [kd.insert((a,c,0),k) for k,(a,c) in enumerate(q)]; kd.balance()
    f=[kd.find((T[t][0],T[t][1],0)) for t in L[1]]; d=np.array([x[2] for x in f]); ix=np.array([x[1] for x in f])
    print('flip',flip,'median',np.median(d),'share matched',(d<1e-3).mean())
    if best is None or (d<1e-3).mean()>best[2]: best=(d,ix,(d<1e-3).mean())
d,ix,_=best; V=np.zeros((len(P),3)); w=np.zeros(len(P)); g=d<1e-3
np.add.at(V,L[0][g],U[ix[g]]); np.add.at(w,L[0][g],1); m=w>0; V[m]/=w[m][:,None]
for sx in (1,-1):
    X=V[m]*[sx,1,1]; print('side',sx,'mean diff',np.linalg.norm((X-X.mean(0))-(A[m]-A[m].mean(0)),axis=1).mean())
sx=min((1,-1),key=lambda s:np.linalg.norm((V[m]*[s,1,1]-(V[m]*[s,1,1]).mean(0))-(A[m]-A[m].mean(0)),axis=1).mean()); V[:,0]*=sx
# points missing in the trimmed neck: move like their nearest neighbours
kd=KDTree(int(m.sum())); I=np.where(m)[0]; [kd.insert(A[j],int(j)) for j in I]; kd.balance()
for j in np.where(~m)[0]:
    nb=kd.find_n(A[j],8); ww=np.array([1/(x[2]+.05) for x in nb]); ww/=ww.sum(); V[j]=A[j]+sum(a*(V[x[1]]-A[x[1]]) for a,x in zip(ww,nb))
print('matched',int(m.sum()),'filled',int((~m).sum())); print(np.linalg.norm(V-A,axis=1).max())
json.dump([[round(float(x),5) for x in v] for v in V],open(OUT,'w'))
# the standard head and its faces beside it, for drawing and measuring without Unreal
Fc=[]
try:
    for _ in range(r.u32()): Fc.append([int(L[0][k]) for k in r.arr('>u4')])
except Exception as e: print('faces',repr(e)[:80])
print('faces',len(Fc)); json.dump({'faces':Fc,'standard':A.round(4).tolist()},open(OUT.replace('.json','_mesh.json'),'w'))
