"""Hairlines and head measures of the three women, whose heads share one size."""
from parts import *
from hair import grow,flow,rope
from face_sculpt import tools
C0=np.array([0,-.012,1.590])
def line(P,lift=0): return np.interp(P[:,1],[-.115,-.092,-.070,-.045,-.022,-.004,.018,.040,.055,.090],[1.640,1.640,1.634,1.614,1.588,1.594,1.588,1.545,1.512,1.500])+lift
def ears(P): X=np.abs(P[:,0]); return (X>.057)&(P[:,1]>-.019)&(P[:,1]<.034)&(P[:,2]<1.5925)
def scalp(P): return (P[:,2]>line(P))&~ears(P)
def depth(P): return np.clip((P[:,2]-line(P))/.040,0,1)
def brows(P,used,rise,thin): X=np.abs(P[:,0]); return used&(P[:,1]<-.06)&(X>.013)&(X<.052)&(np.abs(P[:,2]-(rise+.10*(X-.013)-11*np.clip(X-.034,0,1)**2))<thin)
def smooth_goal(tie,part,strong):
    def g(p,n):
        d=tie-p; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6; x=p[:,0]-part; k=np.exp(-(x/.028)**2)*np.clip((.035-p[:,1])/.06,0,1)*strong; d=d.copy(); d[:,0]+=np.where(x>=0,1,-1)*k; return d
    return g
jit=lambda p,s:np.random.default_rng(len(p)).normal(0,s,len(p))
def inner(P,by=.011):
    """the dark layer under the hair stays back from the edge, where single hairs do the work"""
    return (P[:,2]>line(P)+by)&~ears(P)
def baby(P,N,goal,n=2600,seed=61):
    """short fine hairs along the edge of the hair, fewer and fewer towards the skin"""
    r=np.random.default_rng(seed); d=P[:,2]-line(P); m=(d>-.004)&(d<.013)&~ears(P)&(r.random(len(P))<np.clip((d+.004)/.012,.12,1)); return flow(P,N,m,n,goal,3,.0050,.0009,seed,(.0001,.0010),None,.32,True,(.5,1.3))
sx=lambda p:np.sign(p[0]) if abs(p[0])>.001 else 1
