"""Dale's trapper hat: orange canvas crown, fur flap at the front, ear flaps down with a fur edge. Same frame as hat.py, worn on the head bone."""
from parts import *
from face_sculpt import strands
import dale_face
reset(); f,_=load(WEAR[4]); P=dale_face.shape(np.array([f.matrix_world@v.co for v in f.data.vertices])); C=np.array([0,-.004,1.700]); H=P[P[:,2]>1.575]; H=H[~((H[:,1]<-.06)&(H[:,2]<1.70))]; H=H[~((np.abs(H[:,0])>.074)&(H[:,1]>-.045)&(H[:,1]<.050)&(H[:,2]<1.725))]; q=H-C; rr=np.linalg.norm(q,axis=1); tr=cKDTree(q/rr[:,None])
def rad(d,s=.11): dd,i=tr.query(d,60); w=np.exp(-(dd/s)**2); return (w*rr[i]).sum(1)/w.sum(1)+.35*(rr[i].max(1)-(w*rr[i]).sum(1)/w.sum(1)).clip(0,.03)
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); L=[]; w0=np.zeros((1,len(BN)),np.float32); w0[0,bi('head')]=1
def hem(a):
    g=np.abs((a+np.pi)%(2*np.pi)-np.pi); side=sm((g-1.02)/.26)*sm((2.10-g)/.22); back=sm((g-1.95)/.25); return 1.733-.118*side-.062*back*(1-side)
def pt(a,z,off): 
    d=np.array([math.sin(a),-math.cos(a),0]); el=math.atan2(z-C[2],.100); d=np.array([d[0]*math.cos(el),d[1]*math.cos(el),math.sin(el)]); g=abs((a+np.pi)%(2*np.pi)-np.pi); e=sm((g-.95)/.2)*sm((2.25-g)/.2)*sm((1.72-z)/.03); return C+d*(rad(d[None],.11+.12*e)[0]+.013*e+off)
def add(P2,F,rect,nv,nu,wrap):
    n=normals(P2,F); F=[x[::-1] for x in F] if (n*(P2-P2.mean(0))).sum()<0 else F; U=np.array([(rect[0]+rect[2]*((x//nv)+(nu if wrap and k//(nv-1)==nu-1 and x//nv==0 else 0))/nu,rect[1]+rect[3]*(x%nv)/(nv-1)) for k,g in enumerate(F) for x in g]); L.append((P2,F,U,np.repeat(w0,len(P2),0))); return normals(P2,F)
nu,nv=128,44; G=np.zeros((nu,nv,3)); u=np.arange(nu)/nu*2*np.pi
for i,a in enumerate(u):
    h=hem(a)
    for j in range(nv):
        if j<3: G[i,j]=pt(a,h+.012-.006*j,.004+.002*j)
        elif j<24: t=(j-3)/20; z=h+(1.765-h)*t; G[i,j]=pt(a,z,.0125+.003*math.sin(t*math.pi)+.0012*math.sin(a*23+t*4)*(1-t))
        else:
            k=(j-23)/(nv-24); el0=math.atan2(1.765-C[2],.100); el=el0+(math.pi/2-el0)*k; d=np.array([math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el)]); G[i,j]=C+d*(rad(d[None])[0]+.0125+.012*math.sin(min(1,k*1.3)*math.pi/2)-.0016*abs(math.cos(a*3))**14*(k<.98))
add(G.reshape(-1,3),grid(nu,nv,True),(0,.34,1,.62),nv,nu,True)
furs=[]
def furpiece(G,wrap,rect,n,ln,seed,way=(0,-.1,-.8),wd=.0019):
    P2=G.reshape(-1,3); m=G.shape[1]; F=grid(G.shape[0],m,wrap); N=add(P2,F,rect,m,G.shape[0],wrap); F2=L[-1][1]; p,f_,uu,r=strands(P2,N,None,np.ones(len(P2),bool),n,lambda q:ln,lambda q,k:way,seed,wd,2,1.1,.006,.5); L.append((p,f_,np.c_[rect[0]+rect[2]*uu[:,0],.02+.10*uu[:,1]][np.array([x for g in f_ for x in g])],np.repeat(w0,len(p),0)))
# front flap, turned up
A_=np.linspace(-.92,.92,40); g=np.zeros((40,12,3))
for i,a in enumerate(A_):
    e=(1-abs(a/.92)**6)**.5 if abs(a)<.92 else 0
    for j in range(12): t=j/11; th=t*np.pi; g[i,j]=pt(a,1.747+.050*e*t,.0140+.017*math.sin(min(1,t*2.2)*np.pi/2)*(e*.7+.3)*(1-max(0,t-.8)/.2*.75))
furpiece(g,False,(.02,.14,.6,.16),7500,.0095,3,(0,-.45,.75),.0013)
# fur edge round the ear flaps and the neck
A_=np.linspace(.96,2*np.pi-.96,120); g=np.zeros((120,9,3))
for i,a in enumerate(A_):
    g_=abs((a+np.pi)%(2*np.pi)-np.pi); c=pt(a,hem(a)+.005,.0110-.0065*sm((g_-2.05)/.25)); o=c-C; o[2]=0; o/=np.linalg.norm(o)
    for j in range(9): th=j/8*2*np.pi; g[i,j]=c+.0075*(o*math.cos(th)*.8+np.array([0,0,1.])*math.sin(th))
furpiece(g,False,(.02,.14,.9,.16),9000,.0062,5,(0,-.05,-.5),.0011)
X=concat(L); store('hat',X[0],X[1],X[2],X[3],'M_Dale_Hat'); print('hat',sum(len(f)-2 for f in X[1]))
SZ=1024; y,x=np.mgrid[0:SZ,0:SZ]/SZ; y=1-y; wv=noise(SZ,.7,1,(2.4,.6))+noise(SZ,.7,2,(.6,2.4)); C_=np.array([.80,.15,.010])*(1+.04*wv+.07*noise(SZ,60,3))[...,None]; H=.00006*wv; ro=np.full((SZ,SZ),.88)
v=(y-.34)/.62*43; pan=np.abs(((x*6)%1)-.5)*.10; ln=np.where(v>23,np.maximum(stitch(pan,.003) if 0 else np.exp(-((pan-.004)/.0012)**2),0),0)+np.exp(-((v-23)/.25)**2)+np.exp(-((v-5)/.2)**2); C_*=(1-.35*np.clip(ln,0,1))[...,None]; H-=.0007*ln; dirt=np.clip(noise(SZ,40,8),0,1.5)*.25; C_=C_+(np.array([.08,.05,.03])-C_)*dirt[...,None]
fu=noise(SZ,1.6,5,(.6,3)); m=y<.33; C_[m]=(np.array([.235,.195,.145])*(1+.35*fu)[...,None])[m]; H[m]=(.0006*fu)[m]; ro[m]=.95; m=y<.13; C_[m]=(np.array([.150,.120,.085])+(np.array([.42,.37,.30])-np.array([.150,.120,.085]))*np.clip((y-.02)/.10,0,1)[...,None])[m]*(1+.25*noise(SZ,1.5,7,(.5,3)))[...,None][m]; H[m]=0
save('Dale_Hat',np.clip(C_,0,1),H,ro,.0006,1)
