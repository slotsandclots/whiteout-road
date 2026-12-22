from parts import *
import face_sculpt
reset(); f,_=load('walt_face'); P=face_sculpt.sculpt(np.array([f.matrix_world@v.co for v in f.data.vertices]))
C=np.array([0,-.004,1.700]); H=P[P[:,2]>1.66]; ears=(np.abs(H[:,0])>.082)&(H[:,1]>-.03)&(H[:,1]<.045)&(H[:,2]<1.72); H=H[~ears]
q=H-C; rr=np.linalg.norm(q,axis=1); dirs=q/rr[:,None]; tr=cKDTree(dirs)
nu,nv=144,58
def rad(d,s=.10):
    dd,i=tr.query(d,60); w=np.exp(-(dd/s)**2); return (w*rr[i]).sum(1)/w.sum(1)
# profile runs from under the fold, up the outside of the cuff and over the crown
u=np.arange(nu)/nu*2*np.pi; rows=[]; pat=[]
hem=lambda a:1.7255+.004*np.cos(a)-.016*(1-np.cos(a))/2*1.6   # a=0 front, lower at the back, over the tops of the ears
rng=np.random.default_rng(5); wob=gf(rng.normal(0,1,(nu,nv)),(5,4),mode=('wrap','nearest')); wob/=wob.std()
V3=np.zeros((nu,nv,3)); S=np.zeros((nu,nv))
for j in range(nv):
    t=j/(nv-1)
    for i,a in enumerate(u):
        dx,dy=math.sin(a),-math.cos(a); z0=hem(a); cuffh=.052
        if j<5: z=z0+.030-.030*j/4*1.0; off=.0045; s=-.03+.0075*j                      # inside, going down to the fold
        elif j<20: z=z0+cuffh*(j-5)/14; off=.0135+.0025*math.sin(math.pi*(j-5)/14); s=cuffh*(j-5)/14
        elif j<23: z=z0+cuffh-.007*(j-19)/3; off=.0135-.0065*(j-19)/3; s=cuffh+.002*(j-19)
        else:
            k=(j-22)/(nv-23); z=None; el0=math.atan2(z0+cuffh-.007-C[2],.10); el=el0+(math.pi/2-el0)*k; s=cuffh+.006+.13*k
        if z is not None: el=math.atan2(z-C[2],.098)
        d=np.array([dx*math.cos(el),dy*math.cos(el),math.sin(el)]); r=rad(d[None])[0]
        if z is None: off=.0085+.013*math.sin(min(k*1.25,1)*math.pi/2)**2; r=r+off+.0016*wob[i,j]*math.sin(math.pi*min(k*1.1,1))
        else: r=r+off+.0009*wob[i,j]; 
        p=C+d*r
        if z is None: p=p+np.array([0,.012,.004])*k**2                                  # slack towards the back
        # gathers at the crown
        if z is None and k>.6: p=C+(p-C)*(1-.012*(k-.6)/.4*(1+math.cos(a*9)))
        V3[i,j]=p; S[i,j]=s
P2=V3.reshape(-1,3); F=grid(nu,nv,True,True); n=normals(P2,F); c=(n*(P2-C)).sum(1)[20:].mean()
if c<0: F=[x[::-1] for x in F]
uv=grid_uv(nu,nv,F,lambda i:i/nu,lambda j:.02+.96*j/(nv-1),True)
if c<0: uv=np.array([ (a//1 and a or a,b) for a,b in uv])
# uv order follows the face's vertex order, also when it was turned
o=[];
for k,fc in enumerate(F):
    i=k//(nv-1)
    for x in fc: a,b=divmod(x,nv); a=nu if (i==nu-1 and a==0) else a; o.append((a/nu,.02+.96*b/(nv-1)))
uv=np.array(o); w=np.zeros((len(P2),len(BN)),np.float32); w[:,bi('head')]=1
P3,F3,U3,W3=P2,F,uv,w
store('hat',P3,F3,U3,W3,'M_Walt_Hat')
# rib knit: 1 cm ribs, 4 mm stitches
SZ=1024; y,x=np.mgrid[0:SZ,0:SZ]/SZ; ribs=66; row=np.interp((1-y-.02)/.96*(nv-1),np.arange(nv),np.arange(nv)); L=np.interp(row,np.arange(nv),S.mean(0))
ph=x*ribs*2*np.pi; rb=np.sqrt(np.clip(.5+.5*np.cos(ph),0,1)); chev=np.sin(L/.0042*2*np.pi+np.abs(((x*ribs*2)%1)-.5)*2.6*np.pi)
hgt=.0011*rb+.00028*chev*rb+.00012*noise(SZ,1.2,1); colr=np.array([.052,.058,.066])[None,None]*(.55+.5*rb+.14*chev*rb)[...,None]*(1+.10*noise(SZ,60,2)+.09*noise(SZ,1,3))[...,None]
tx=2*np.pi*.105/SZ; save('Walt_Hat',colr,hgt,np.full((SZ,SZ),.95),tx*1.0,1); print('hat',len(P3),len(F3),c)
