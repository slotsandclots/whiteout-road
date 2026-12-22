"""Irene, 67: silver hair combed back into a braid that is coiled at the back of her head. Saves work/face1.blend"""
from women import *
def shape(P):
    D,X,push,scale,groove=tools(P); push((.046,-.070,1.530),(.018,.022,.013),(.0030,-.0015,-.0025)); push((0,-.060,1.488),(.028,.026,.012),(0,-.004,-.003)); push((.032,-.094,1.560),(.012,.012,.004),(0,-.0012,0)); return P+D
th=lambda P:.0015+.0070*depth(P)
def sets(P,N,used): return [(brows(P,used,1.5945,.0026),300,lambda p:.0085,lambda p,n:(sx(p),0,.15-12*max(0,abs(p[0])-.032)),32,.0005,.4,.3,.001,0)]
def extra(P,N):
    s=scalp(P); H=P+N*np.where(s,th(P),0)[:,None]
    def back(p,n): d=np.c_[p[:,0]*1.2,np.full(len(p),.75),np.where(p[:,1]>.02,.55,.15)+0*p[:,0]]; return d/np.linalg.norm(d,axis=1,keepdims=True)
    out=[flow(H,N,s,3600,back,8,.013,.0040,5,(.0006,.0024),None,.10),flow(H,N,s&(P[:,2]<line(P)+.011),1300,back,6,.012,.0022,6,(.0002,.0014),None,.20),flow(H,N,s,420,back,6,.012,.0014,11,(.0030,.0075),None,.45)]
    t=cKDTree(H); path=[]
    for a in np.linspace(0,1,150):      # coiled at the back of the head
        r_=.043*(1-a)+.006; b=a*2.35*2*np.pi; q=np.array([0,.062,1.612])+r_*(math.cos(b)*np.array([1.,0,0])+math.sin(b)*np.array([0,-.45,.89])); d,j=t.query(q,8); c=H[j].mean(0); n=N[j].mean(0); n/=np.linalg.norm(n); path.append(c+n*(.0075+.013*a))
    path=np.array(path); path=np.stack([gf(path[:,k],2,mode='nearest') for k in range(3)],1); top=int(cKDTree(P).query([0,.075,1.612])[1])
    for v,f,u in rope(path,.0062,.0038,.0064,13,lambda c:np.array([0,.9,.45]),.75,9,300): out.append((v,f,u,np.full(len(v),top)))
    return [(a,b,np.c_[u_[:,0]*.23+.01,u_[:,1]],r) for a,b,u_,r in out]
if __name__=='__main__': grow(shape,None,sets,cut=lambda Q:(Q[:,2]<1.350)|((Q[:,2]<1.385)&(np.abs(Q[:,0])>.075)),tones=(((.055,.053,.052),(.40,.39,.38)),((.10,.097,.095),(.62,.61,.60)),((.045,.044,.044),(.30,.29,.28)),((.12,.115,.11),(.58,.57,.56))),cap=scalp,extra=extra,thick_=th)
