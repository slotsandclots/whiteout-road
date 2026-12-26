"""Spectacles on the head bone, stored as the 'hat' of somebody who goes without one. Wire or horn rims; the glass itself is left out, because our cloth material is not transparent. Run after face.py"""
from parts import *
from lib import ME
from mix import Frame
if 'glasses' not in ME: raise SystemExit
O=ME['glasses']; FR=Frame(WEAR[4]); bpy.ops.wm.open_mainfile(filepath=WORK+'face1.blend'); o=next(x for x in bpy.data.objects if x.type=='MESH' and 'LOD0' in x.name); M=np.array(o.matrix_world); P=coords(o)@M[:3,:3].T+M[:3,3]
def of(k): return np.unique([v for p in o.data.polygons if k in o.data.materials[p.material_index].name for v in p.vertices])
eye=FR.to(P[of('eyeLeft')]); sk=FR.to(P[of('head_shader')]); reset(); e=(eye.min(0)+eye.max(0))/2; ex,ez=abs(e[0]),e[2]; front=eye[:,1].min(); t=cKDTree(sk)
nose=sk[(np.abs(sk[:,0])<.004)&(np.abs(sk[:,2]-(ez+.001))<.004)&(sk[:,1]<-.08)][:,1].min(); w_,h_=O.get('size',(.0235,.0190)); cx=max(ex,w_+.0085); y0=min(front-.0125,nose+.006); wrap=.10; TH=O.get('thick',.0016); L=[]
W1=lambda n:np.eye(len(BN),dtype=np.float32)[[bi('head')]*n]
def tube(p,r,closed=False,k=8,uv=(.05,.05)):
    p=np.array(p,float); n=len(p); T_=np.roll(p,-1,0)-np.roll(p,1,0) if closed else np.gradient(p,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); up=np.array([0,0,1.]) if abs(T_[:,2]).mean()<.6 else np.array([0,1.,0]); up=np.array([0,1.,0]) if closed else up; a=np.cross(T_,up); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(T_,a); r=np.broadcast_to(r,(n,))
    G=np.stack([p+(a*math.cos(q)+b*math.sin(q))*r[:,None] for q in np.arange(k)/k*2*np.pi],1); V_=G.reshape(-1,3); F=[(i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j) for i in range(n if closed else n-1) for j in range(k)]
    if (normals(V_,F)*(V_-p.repeat(k,0))).sum()<0: F=[f[::-1] for f in F]
    L.append((V_,F,np.tile(uv,(4*len(F),1)),W1(len(V_))))
for s in(1,-1):
    q=np.arange(48)/48*2*np.pi; ro=lambda v,e_:np.sign(v)*np.abs(v)**e_; x=cx+w_*ro(np.cos(q),.82); z=ez-.0015+h_*ro(np.sin(q),.82)-.0012*np.cos(q); y=y0+wrap*(x-cx+w_)+.0; tube(np.c_[s*x,y,z],TH,True)
    # the arm: from the outer edge back over the ear
    h0=np.array([cx+w_+.0012,y0+wrap*2*w_,ez+.006]); er=sk[(sk[:,0]>.070)&(np.abs(sk[:,1]+.002)<.012)&(sk[:,2]>1.68)]; wide=lambda y,z:sk[(sk[:,0]>0)&(np.abs(sk[:,1]-min(y,-.030))<.006)&(np.abs(sk[:,2]-z)<.006)][:,0].max(); X=[h0]
    for k in np.linspace(.12,1,12): y=h0[1]*(1-k)-.004*k; z=h0[2]-.002*k; X.append(np.array([max(h0[0]*(1-k)+.070*k,wide(y,z)+.0030),y,z]))
    hull=np.array(X); [hull.__setitem__((i,0),max(hull[i,0],max((hull[a_,0]*(b_-i)+hull[b_,0]*(i-a_))/(b_-a_) for a_ in range(i) for b_ in range(i+1,13)))) for i in range(1,12)]; X=list(hull)          # a straight wire touches only where the head is widest
    for k in np.linspace(.2,1,6): X.append(X[12]+np.array([-.006*k,.030*k,-.022*k*k]))
    X=np.array(X)*[s,1,1]; d,i=t.query(X); tube(X,np.linspace(TH*1.15,TH*.85,len(X)))
br=[(x,y0-.0018+.004*(abs(x)/(cx-w_))**2,ez+.0045+.0030*(1-(x/(cx-w_))**2)) for x in np.linspace(-(cx-w_)-.0005,(cx-w_)+.0005,9)]; tube(br,TH)
X=concat(L); store('hat',FR.back(X[0]),X[1],X[2],X[3],'M_%s_Hat'%WHO.title()); S=64; save(WHO.title()+'_Hat',np.zeros((S,S,3))+np.array(O['col']),np.zeros((S,S)),np.full((S,S),.35),.001,1,np.full((S,S),O.get('metal',0.))); print('glasses',sum(len(f)-2 for f in X[1]),'eye',ex,ez,'front',y0)
