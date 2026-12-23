"""Toby from the standard MetaHuman head with a little of our Toby in it. blender -b -P shapeA.py -- OUR.json MESH.json OUT.json"""
import json,sys,numpy as np
H=np.array(json.load(open(sys.argv[-3]))); St=np.array(json.load(open(sys.argv[-2]))['standard']); k=np.ptp(H,axis=0).mean()/np.ptp(St,axis=0).mean()
St=(St-St.mean(0))*k+H.mean(0); P=.75*St+.25*H; A=P.copy(); sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); sg=np.where(P[:,0]>=0,1.,-1.); one=np.ones((len(P),2))
nose=P[P[:,1].argmax()]; N=nose[2]; Y=nose[1]
def w(c,r): q=np.c_[np.abs(P[:,0]),P[:,1:]]-c; return np.exp(-(np.linalg.norm(q/np.array(r),axis=1))**2)
def push(c,r,d):
    q=w(c,r); P[:,0]+=sg*q*d[0]; P[:,1]+=q*d[1]; P[:,2]+=q*d[2]
def scale(c,r,s):
    q=np.c_[np.abs(P[:,0]),P[:,1:]]-c; P[:]+=w(c,r)[:,None]*q*(np.array(s)-1)*np.c_[sg,one]
z=P[:,2]-N; P[:,0]*=1-.045*(1-sm((z-6)/9))-.03*sm(-z/5)*sm((z+13)/5)      # face a little narrower, jaw a little more
f=sm(-z/7)*sm((z+17)/8)*sm((P[:,1]+1)/5); P[:,2]+=.55*f                    # shorter lower face
scale((0,Y-1.2,N),(2.6,2.6,2.2),(.92,.93,.94))                              # smaller nose
push((0,Y-2,N-6),(2.2,2,1.6),(0,-.2,.12)); push((4.2,Y-5,N-1),(2.6,3,2.4),(0,.16,0))  # softer chin, a little cheek
n=sm((-7.0-z)/3)*sm((z+22.5)/5); P[:,0]*=1-.08*n; P[:,1]-=.07*n*(P[:,1]-.5)            # slim neck
print('largest move cm',np.linalg.norm(P-A,axis=1).max()); json.dump(np.round(P,5).tolist(),open(sys.argv[-1],'w'))
