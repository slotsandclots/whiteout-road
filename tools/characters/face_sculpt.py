"""Walt's own face: position-based sculpt (same on every LOD), plus hair strands grown on it."""
from garment import *
def tools(P):
    """soft brushes that work on both halves of the face; they add up in D"""
    s=np.where(P[:,0]>=0,1,-1.); X=np.abs(P[:,0])
    def g(c,r): 
        r=np.broadcast_to(r,3); return np.exp(-(((X-c[0])/r[0])**2+((P[:,1]-c[1])/r[1])**2+((P[:,2]-c[2])/r[2])**2)/2)
    def push(c,r,d): 
        w=g(c,r); 
        if c[0]==0: w=w
        D[:,0]+=w*d[0]*s; D[:,1]+=w*d[1]; D[:,2]+=w*d[2]
    def scale(c,r,k):
        w=g(c,r)[:,None]; k=np.broadcast_to(k,3); q=np.c_[X,P[:,1:]]-np.array(c); D[:]+=w*q*(k-1)*np.c_[s,np.ones((len(P),2))]
    def groove(a,b,depth,wd,side=0):
        a,b=np.array(a),np.array(b); q=np.c_[X,P[:,1:]]-a; L=b-a; t=np.clip((q@L)/(L@L),0,1); c=a+t[:,None]*L; v=np.c_[X,P[:,1:]]-c
        d=np.sqrt(v[:,0]**2+v[:,2]**2); fade=np.exp(-(v[:,1]/.012)**2)*np.sin(np.pi*np.clip(t*.84+.08,0,1)); D[:,1]+=depth*np.exp(-(d/wd)**2/2)*fade
        if side: D[:,1]-=side*np.exp(-((d-wd*2.4)/(wd*1.5))**2/2)*fade*(v[:,0]>0); D[:,0]+=s*side*.8*np.exp(-((d-wd*2.4)/(wd*1.5))**2/2)*fade*(v[:,0]>0)
    D=np.zeros_like(P); return D,X,push,scale,groove
def sculpt(P):
    P=P.copy(); D,X,push,scale,groove=tools(P)
    scale((0,-.128,1.655),(.016,.016,.012),(1.30,1.22,1.18)); push((0,-.139,1.656),(.010,.012,.008),(0,-.0025,-.0035))
    push((0,-.124,1.685),(.007,.012,.008),(0,-.0030,0)); push((.016,-.12,1.652),(.006,.010,.007),(.0025,-.001,0))
    scale((.080,0,1.67),(.018,.030,.030),(1.18,1.12,1.14)); push((.083,-.012,1.648),(.010,.012,.009),(.001,0,-.004))
    push((.052,-.076,1.598),(.017,.022,.013),(.0065,-.0035,-.0085)); push((.056,-.080,1.632),(.018,.022,.018),(.0050,-.0025,-.001))
    push((0,-.070,1.566),(.036,.028,.012),(0,-.0110,-.0100)); push((.056,-.020,1.560),(.022,.040,.020),(.0070,0,0)); push((0,-.060,1.545),(.030,.03,.018),(0,-.008,0))
    push((.037,-.106,1.6795),(.011,.012,.0042),(0,-.0024,-.0008)); push((.040,-.102,1.6705),(.013,.012,.0032),(0,.0022,0))
    push((.044,-.110,1.7125),(.014,.014,.0060),(0,-.0016,-.0026)); push((.012,-.122,1.711),(.007,.012,.007),(0,-.0018,-.001))
    groove((.019,-.119,1.651),(.041,-.101,1.606),.0026,.0026,.0024); groove((.031,-.109,1.612),(.036,-.100,1.588),.0020,.0024,.0014)
    groove((.004,-.124,1.713),(.0055,-.124,1.698),.0014,.0013)
    for a,b in(((.056,-.086,1.699),(.070,-.070,1.707)),((.056,-.086,1.694),(.071,-.068,1.695)),((.056,-.087,1.689),(.069,-.070,1.683))): groove(a,b,.0011,.0013)
    zf=P[:,2]; ff=np.exp(-(X/.045)**4)*(P[:,1]<-.08)*np.clip((zf-1.722)/.006,0,1)*np.clip((1.755-zf)/.006,0,1); D[:,1]+=.0008*np.cos(zf*2*np.pi/.0095)*ff
    e=np.exp(-((np.abs(X-.035)/.019)**4+(np.abs(P[:,2]-1.6965)/.0085)**4))*(P[:,1]<-.07); D*=(1-e)[:,None]          # the lids stay on the eyeball
    return P+D
def strands(P,N,Wrow,mask,n,length,direc,seed,width=.0006,segs=4,lift=.35,curl=.0015,gravity=0):
    """ribbons rooted on masked vertices. direc(p,n)->direction. returns P,F,uv,root vertex per point"""
    r=np.random.default_rng(seed); ids=np.nonzero(mask)[0]; tree=cKDTree(P); ar=tree.query(P[ids],6)[0][:,1:].mean(1)**2; pick=r.choice(ids,n,p=ar/ar.sum()); wild=.06 if width<.0004 else .2; T3=[];F=[];U=[];R=[]
    tree=cKDTree(P)
    for q,i in enumerate(pick):
        j=r.choice(tree.query(P[i],6)[1]); t=r.random(); j2=r.choice(tree.query(P[i],6)[1]); t2=r.random()*(1-t); p=P[i]*(1-t-t2)+P[j]*t+P[j2]*t2; nn=N[i]; d=np.array(direc(p,nn),float); d-=nn*(d@nn); d/=np.linalg.norm(d)+1e-9
        d=d+r.normal(0,wild,3); L=length(p)*r.triangular(.45,.95,1.15); v=nn*lift+d; v/=np.linalg.norm(v); st=L/segs; c=p-nn*.0008; base=len(T3); tw=r.uniform(-.7,.7)*(wild>.1); cv=r.normal(0,1,3)*(wild>.1)
        for k in range(segs+1):
            f=k/segs; side=np.cross(v,nn); side/=np.linalg.norm(side)+1e-9; side=side*math.cos(tw)+nn*math.sin(tw)
            wd=width*(1-f**2*.85)
            for sg in(-1,1): T3.append(c+side*sg*wd/2); U.append((q/n,f)); R.append(i)
            v=v+(d*.35-nn*lift*.45+np.array([0,0,-gravity]))/segs*1.4+cv*curl*60*st; v/=np.linalg.norm(v); c=c+v*st
            dd,ii=tree.query(c); e=(c-P[ii])@N[ii]
            if e<.0006 and k: c=c+N[ii]*(.0006-e)
        for k in range(segs): a=base+2*k; F.append((a,a+1,a+3,a+2))
    return np.array(T3),F,np.array(U),np.array(R)
