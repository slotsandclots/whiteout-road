"""Makes the approved Toby shape younger without touching eye size or face width. blender -b -P younger.py -- IN.json OUT.json"""
import json,sys,numpy as np
P=np.array(json.load(open(sys.argv[-2]))); A=P.copy(); sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); sg=np.where(P[:,0]>=0,1.,-1.); one=np.ones((len(P),2))
nose=P[P[:,1].argmax()]; N,Y=nose[2],nose[1]; E=N+3.9                    # nose tip, eye line
def w(c,r): q=np.c_[np.abs(P[:,0]),P[:,1:]]-c; return np.exp(-(np.linalg.norm(q/np.array(r),axis=1))**2)
def push(c,r,d):
    k=w(c,r); P[:,0]+=sg*k*d[0]; P[:,1]+=k*d[1]; P[:,2]+=k*d[2]
def scale(c,r,s):
    q=np.c_[np.abs(P[:,0]),P[:,1:]]-c; P[:]+=w(c,r)[:,None]*q*(np.array(s)-1)*np.c_[sg,one]
z=P[:,2]; front=sm((P[:,1]+1)/6)
d=np.clip(E-1.0-z,0,9.5); P[:,2]+=.105*d*front*sm((z-(N-15))/5)            # shorter from the eyes to the chin
N2=N+.105*2.9
scale((0,Y-1.3,N2),(2.3,2.8,2.4),(.86,.88,.90)); push((0,Y-.2,N2),(1.3,1.6,1.3),(0,-.28,.12)); push((0,Y-1.7,N2+2.6),(1.0,1.6,1.8),(0,-.22,0)) # small nose, low bridge
push((2.6,Y-2.4,E+2.2),(3.0,2.0,1.2),(0,-.30,.12)); push((0,Y-2.2,E+1.9),(1.5,1.6,1.4),(0,-.20,0)); push((0,Y-3.4,E+5.6),(4.5,2.8,2.6),(0,.22,0)) # flat brow, round forehead
push((0,Y-2,N-4.9),(2.4,2.2,1.5),(0,-.25,.18)); push((3.2,Y-4,N-4.6),(2.2,2.6,1.7),(-.28,-.05,.12))  # small chin
push((3.9,Y-4.6,N2-.8),(2.0,2.6,1.9),(0,.16,0))                                                        # soft cheek, no wider
back=sm((5-P[:,1])/6); n=sm((N-6.4+3.6*back-P[:,2])/(2.8+2.6*back))*sm((P[:,2]-(N-22.5))/5); P[:,0]*=1-.13*n; P[:,1]-=.11*n*(P[:,1]-.5)           # slim neck
print('largest move cm',np.linalg.norm(P-A,axis=1).max()); json.dump(np.round(P,5).tolist(),open(sys.argv[-1],'w'))
