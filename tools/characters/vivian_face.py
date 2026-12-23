"""Vivian, 41: her pack face with a sharper brow, dark hair parted at the side and pinned into a low bun. Saves work/face1.blend"""
from women import *
TIE=np.array([0,.078,1.545])
def shape(P):
    D,X,push,scale,groove=tools(P); push((.050,-.070,1.545),(.016,.02,.014),(-.0012,0,0)); push((.036,-.095,1.592),(.016,.014,.006),(0,-.0012,-.0008)); groove((.017,-.105,1.545),(.031,-.093,1.522),.0010,.0024,.0006); groove((.0035,-.108,1.600),(.0045,-.108,1.589),.0007,.0012); return P+D
th=lambda P:.0008+.0085*depth(P)*(1-.55*np.exp(-((P[:,0]-.022)/.005)**2)*(P[:,1]<.03))
def sets(P,N,used): return [(brows(P,used,1.5925,.0030),620,lambda p:.0070,lambda p,n:(sx(p),0,.22-12*max(0,abs(p[0])-.032)),32,.00032,.06,.1,0,0)]
def extra(P,N):
    s=scalp(P); H=P+N*np.where(s,th(P),0)[:,None]; g=smooth_goal(TIE,.022,1.5); stop=lambda p:np.linalg.norm(p-TIE,axis=1)<.024; keep=lambda p:stop(p)|(~scalp(p)&(p[:,1]<.03)); out=[flow(H,N,s,5800,g,6,.0233,.0021,5,(.0003,.0030),keep,.11,True,(.6,1.2)),flow(H,N,s,1300,g,5,.021,.0011,15,(.0018,.0050),keep,.22,True),flow(H,N,s&(P[:,2]<line(P)+.012),2300,g,4,.0163,.0011,6,(.0001,.0013),keep,.20,True,(.5,1.2)),baby(P,N,g)]
    # the bun: a coil of rope laid round itself
    c=TIE+[0,.022,-.004]; root=int(cKDTree(P).query(TIE)[1]); R=np.array([.040,.026,.034]); u,v=np.meshgrid(np.linspace(0,np.pi,26),np.linspace(0,2*np.pi,41)[:-1],indexing='ij'); q=np.stack([np.sin(u)*np.cos(v),np.cos(u),np.sin(u)*np.sin(v)],-1).reshape(-1,3); r_=1+.055*np.sin(3*v.ravel()+7*u.ravel())*np.sin(u.ravel()); BP=c+q*R*r_[:,None]; BF=grid(26,40,False)
    BF=[(i*40+j,i*40+(j+1)%40,(i+1)*40+(j+1)%40,(i+1)*40+j) for i in range(25) for j in range(40)]; BN_=normals(BP,BF); 
    if (BN_*(BP-c)).sum()<0: BF=[f[::-1] for f in BF]; BN_=-BN_
    out.append((BP,BF,np.c_[(v.ravel()*1.3)%1*.85,np.full(len(BP),.10)],np.full(len(BP),root)))
    turn=lambda p,n:np.cross(np.tile([0,1.,0],(len(p),1)),p-c)/.03+(c+[0,.03,0]-p)*7
    a=flow(BP,BN_,np.ones(len(BP),bool),600,turn,9,.0145,.0056,8,(.0003,.0030),None,.12); out.append((a[0],a[1],a[2],np.full(len(a[0]),root))); return [(a,b,np.c_[u_[:,0]*.23+.01,u_[:,1]],r) for a,b,u_,r in out]
if __name__=='__main__': grow(shape,None,sets,cut=lambda Q:(Q[:,2]<1.350)|((Q[:,2]<1.385)&(np.abs(Q[:,0])>.075)),tones=(((.007,.005,.005),(.024,.017,.013)),((.013,.009,.007),(.060,.040,.028)),((.008,.006,.005),(.034,.023,.017)),((.016,.011,.009),(.075,.050,.034))),cap=inner,extra=extra,thick_=th)
