"""New faces out of the pack's seven: a head keeps its own bones and mesh and is moved part of the way towards, or away from, other heads."""
from lib import *
import numpy as np
from scipy.spatial import cKDTree
def fit(A,B):
    """size and place that lay B over A"""
    a,b=A.mean(0),B.mean(0); s=((A-a)*(B-b)).sum()/((B-b)**2).sum(); return s,a-s*b
def head(n): return np.load(HEADS+n+'.npz')
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def mix(P,base,parts):
    """P: the points of the head `base` as imported; parts: {other head: how much}"""
    H=head(base); vi=H['vi']; L=H['L']; assert int(H['n'])==len(P); n=np.bincount(vi,minlength=len(P))[:,None]; skin,eyes=H['skin'],H['eyes']; up=skin&(L[:,2]>L[skin,2].max()-.24); D=np.zeros_like(L,dtype=float)
    for o,w in parts.items():
        O=head(o)['L'].astype(float); s,t=fit(L[up],O[up]); D+=w*(s*O+t-L)
    c=[L[eyes&(k*L[:,0]>0)].mean(0) for k in(1,-1)]; d=[D[eyes&(k*L[:,0]>0)].mean(0) for k in(1,-1)]
    for q,e in zip(c,d): D-=e*np.exp(-(np.linalg.norm(L-q,axis=1)/.030)**4)[:,None]          # the eyes stay on their bones
    D[eyes]=0; g=np.minimum(*[np.linalg.norm(L-q,axis=1) for q in c]); top=L[skin,2].max(); D*=(sm((L[:,2]-(top-.33))/.075)*(1-.45*np.exp(-(g/.0165)**6)))[:,None]
    Q=np.zeros((len(P),3)); np.add.at(Q,vi,D); return P+Q/n.clip(1)
class Frame:
    """a woman's head in the measures of the men's, so that one set of brushes fits all"""
    def __init__(s,base):
        A=head('walt_face')['L'].astype(float); B=head(base)['L'].astype(float); k=head(base)['skin']&(B[:,2]>B[:,2].max()-.24); s.s,s.t=(1.,np.zeros(3)) if not base.startswith('f_') else fit(A[k],B[k])
    def to(s,P): return P*s.s+s.t
    def back(s,P): return (P-s.t)/s.s
