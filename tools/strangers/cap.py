"""A knitted hat, loose or tight, plain or striped, with or without a bobble. Same frame as the head, worn on the head bone. Run after face.py"""
from parts import *
from lib import ME
from mix import Frame
from face_sculpt import strands
if 'cap' not in ME: raise SystemExit          # goes without a hat
O=ME['cap']; FR=Frame(WEAR[4]); bpy.ops.wm.open_mainfile(filepath=WORK+'face1.blend'); o=next(x for x in bpy.data.objects if x.type=='MESH' and 'LOD0' in x.name); M=np.array(o.matrix_world); P=coords(o)@M[:3,:3].T+M[:3,3]; sk=np.unique([v for p in o.data.polygons if 'head_shader' in o.data.materials[p.material_index].name for v in p.vertices]); P=FR.to(P[sk]); reset()
C=np.array([0,-.004,1.700]); H=P[P[:,2]>1.66]; H=H[~((np.abs(H[:,0])>.082)&(H[:,1]>-.03)&(H[:,1]<.045)&(H[:,2]<1.72))]; q=H-C; rr=np.linalg.norm(q,axis=1); tr=cKDTree(q/rr[:,None]); nu,nv=144,58
def rad(d,s=.10): dd,i=tr.query(d,60); w=np.exp(-(dd/s)**2); return (w*rr[i]).sum(1)/w.sum(1)
cuffh=O.get('cuff',.052); low=O.get('low',0); sl=O.get('slack',.013); tall=O.get('tall',.004); hem=lambda a:1.7255-low+.004*np.cos(a)-.0128*(1-np.cos(a)); rng=np.random.default_rng(O.get('seed',5)); wob=gf(rng.normal(0,1,(nu,nv)),(5,4),mode=('wrap','nearest')); wob/=wob.std(); V3=np.zeros((nu,nv,3)); S=np.zeros(nv)
for j in range(nv):
    for i in range(nu):
        a=i/nu*2*np.pi; dx,dy=math.sin(a),-math.cos(a); z0=hem(a); k=0
        if j<5: z=z0+.030-.0075*j; off=.0045; S[j]=-.03+.0075*j
        elif j<20: z=z0+cuffh*(j-5)/14; off=.0135+.0025*math.sin(math.pi*(j-5)/14); S[j]=cuffh*(j-5)/14
        elif j<23: z=z0+cuffh-.007*(j-19)/3; off=.0135-.0065*(j-19)/3; S[j]=cuffh+.002*(j-19)
        else: k=(j-22)/(nv-23); z=None; e0=math.atan2(z0+cuffh-.007-C[2],.10); el=e0+(math.pi/2-e0)*k; S[j]=cuffh+.006+.13*k
        if z is not None: el=math.atan2(z-C[2],.098)
        d=np.array([dx*math.cos(el),dy*math.cos(el),math.sin(el)]); r=rad(d[None])[0]+(.0085+sl*math.sin(min(k*1.25,1)*math.pi/2)**2+.0016*(1+sl*30)*wob[i,j]*math.sin(math.pi*min(k*1.1,1)) if z is None else off+.0009*wob[i,j]); p=C+d*r
        if z is None:
            p=p+np.array([0,.012+sl*.8,tall])*k**2
            if k>.6: p=C+(p-C)*(1-.012*(k-.6)/.4*(1+math.cos(a*9)))
        V3[i,j]=p
P2=V3.reshape(-1,3); F=grid(nu,nv,True,True); n=normals(P2,F); F=[x[::-1] for x in F] if (n*(P2-C)).sum(1)[20:].mean()<0 else F; uv=np.array([((nu if (k//(nv-1)==nu-1 and x//nv==0) else x//nv)/nu*.94,.02+.96*(x%nv)/(nv-1)) for k,f in enumerate(F) for x in f]); w=lambda n:np.eye(len(BN),dtype=np.float32)[[bi('head')]*n]; L=[(P2,F,uv,w(len(P2)))]
if O.get('bobble'):
    c=V3[:,-1].mean(0)+[0,0,.018]; g=np.random.default_rng(2).normal(0,1,(2600,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); t=cKDTree(g); R_=.021; q=np.array([c+R_*.55*x for x in g]); a,f,u,_=strands(q,g,None,np.ones(len(q),bool),4200,lambda p:R_*.62,lambda p,n:(math.sin(p[0]*900),math.cos(p[1]*800),.1),5,.0022,2,1.6,.004,.05); L.append((a,f,np.c_[.955+.035*u[:,0],.02+.9*u[:,1]][np.array([x for q_ in f for x in q_])],w(len(a))))
if O.get('visor'):          # a cap with a peak instead of a knitted edge
    G=[]
    for u in np.linspace(-1,1,31):
        a=u*.98; b_=V3[int(round((a%(2*np.pi))/(2*np.pi)*nu))%nu,14]; r=[]
        for t in np.linspace(0,1,9): e=(1-abs(u)**2.6)**.5 if abs(u)<1 else 0; r.append(b_*[1,1,1]+np.array([b_[0]*.06*t,-.074*t*e,-.004-.026*t*e*(.35+.65*t)-.016*u*u*t*e]))
        G.append(r)
    G=np.array(G); g=G.reshape(-1,3); f=grid(31,9); f=f if normals(g,f)[:,2].mean()>0 else [q[::-1] for q in f]; L.append(thick(g,f,np.array([(.955+.035*(q//9)/30,.02+.9*(q%9)/8) for f_ in f for q in f_]),w(len(g)),.0035))
X=concat(L); store('hat',FR.back(X[0]),X[1],X[2],X[3],'M_%s_Hat'%WHO.title())
SZ=1024; y,x=np.mgrid[0:SZ,0:SZ]/SZ; x=x/.94; y=1-y; nr=O.get('ribs',66); row=np.interp((y-.02)/.96*(nv-1),np.arange(nv),np.arange(nv)); T_=np.interp(row,np.arange(nv),S); ph=x*nr*2*np.pi; rb=np.sqrt(np.clip(.5+.5*np.cos(ph),0,1)); ch=np.sin(T_/.0042*2*np.pi+np.abs(((x*nr*2)%1)-.5)*2.6*np.pi); h=.0011*rb+.00028*ch*rb+.00012*noise(SZ,1.2,1); c=np.zeros((SZ,SZ,3))+np.array(O['col'])
for a,b,cc in O.get('bands',()): c[(T_>a)&(T_<b)]=cc
if O.get('visor'): pa=np.minimum((x*6)%1,1-(x*6)%1)*.10; wv=noise(SZ,.7,1,(2.4,.6))+noise(SZ,.7,2,(.6,2.4)); ln=np.exp(-((pa-.003)/.0012)**2)+np.exp(-((T_-cuffh)/.0015)**2); h=.00007*wv-.0006*ln; rb=.9+.03*wv; ch=0*rb; c*=(1-.30*np.clip(ln,0,1))[...,None]; fr=(np.abs(x-np.round(x))<.17)&(T_>.004); c[fr]=O.get('front',O['col']); pt=(np.abs(x-np.round(x))<.058)&(np.abs(T_-.036)<.014); c[pt]=O.get('patch',O['col'])
c=c*(.55+.5*rb+.14*ch*rb)[...,None]*(1+.10*noise(SZ,60,2)+.09*noise(SZ,1,3))[...,None]; m=x*.94>.948; c[m]=np.array(O.get('bobble') or O['col'])*np.clip(.35+.9*y[m],0,1.1)[:,None]; save(WHO.title()+'_Hat',np.clip(c,0,1),h,np.full((SZ,SZ),.95),2*np.pi*.105/SZ,1); print('hat',sum(len(f)-2 for f in X[1]))
