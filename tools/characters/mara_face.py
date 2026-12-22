"""Mara, 34: short natural hair, rounded, with tight curls. Saves work/face1.blend"""
from women import *
from face_sculpt import strands
def shape(P):
    D,X,push,scale,groove=tools(P); push((.046,-.080,1.560),(.016,.02,.014),(.0012,-.0012,0)); groove((.015,-.106,1.548),(.029,-.094,1.524),.0007,.0022,.0004); return P+D
def th(P): d=depth(P); return .0025+.0185*d**.6
def sets(P,N,used): return [(brows(P,used,1.5930,.0027),420,lambda p:.0085,lambda p,n:(sx(p),0,.18-12*max(0,abs(p[0])-.032)),32,.0005,.35,.2,.0010,0)]
def extra(P,N):
    s=scalp(P); H=P+N*np.where(s,th(P),0)[:,None]; r=np.random.default_rng(4); H=H+N*(r.normal(0,.0016,len(P))*s)[:,None]
    a,b,u,rt=strands(H,N,None,s,15000,lambda p:.0088,lambda p,n:(math.sin(p[0]*900+p[2]*500),math.cos(p[1]*800),math.sin(p[2]*900)),7,.0021,2,.50,.0050,.1)
    a2,b2,u2,r2=strands(P+N*.001,N,None,s&(depth(P)<.30),4200,lambda p:.0055,lambda p,n:(math.sin(p[0]*900),.5,.6),8,.0011,2,.8,.004,0)
    return [(a,b,np.c_[u[:,0]*.23+.01,u[:,1]],rt),(a2,b2,np.c_[u2[:,0]*.23+.01,u2[:,1]],r2)]
if __name__=='__main__': grow(shape,None,sets,cut=lambda Q:(Q[:,2]<1.350)|((Q[:,2]<1.385)&(np.abs(Q[:,0])>.075)),tones=(((.006,.005,.0045),(.026,.018,.013)),)*4,cap=scalp,extra=extra,thick_=th)
