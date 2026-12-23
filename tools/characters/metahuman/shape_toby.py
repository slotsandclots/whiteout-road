"""Makes the points of match_head.py for Toby younger. blender -b -P shape_toby.py -- IN.json OUT.json"""
import json,sys,numpy as np
P=np.array(json.load(open(sys.argv[-2]))); A=P.copy(); sg=np.where(P[:,0]>=0,1.,-1.); sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def w(c,r): q=np.c_[np.abs(P[:,0]),P[:,1:]]-c; return np.exp(-(np.linalg.norm(q/np.array(r),axis=1))**2)
def push(c,r,d):
    k=w(c,r); P[:,0]+=sg*k*d[0]; P[:,1]+=k*d[1]; P[:,2]+=k*d[2]
def scale(c,r,s):
    k=w(c,r)[:,None]; q=np.c_[np.abs(P[:,0]),P[:,1:]]-c; P[:]+=k*q*(np.array(s)-1)*np.c_[sg,np.ones((len(P),2))]
f=sm((166.2-P[:,2])/6.5)*sm((P[:,2]-148.5)/8)*sm((P[:,1]+1)/5); P[:,2]+=.6*f           # shorter lower face
k=w((3.45,9.8,169.75),(2.5,2.6,1.9)); q=np.c_[np.abs(P[:,0]),P[:,1:]]-np.array((3.45,9.6,169.75)); P+=(k[:,None]**.5)*q*.065*np.c_[sg,np.ones((len(P),2))]
push((5.7,7.4,166.4),(2.2,3.0,2.4),(-.55,-.30,.05)); push((4.0,9.4,165.2),(1.8,2.2,1.8),(0,.12,.05))   # cheeks
push((5.8,4.8,161.8),(2.0,2.8,1.8),(-.08,0,.15)); push((0,11.3,160.2),(2.0,1.8,1.4),(0,-.22,.12))      # jaw, chin
scale((0,12.8,165.7),(2.6,2.6,2.2),(.93,.94,.95)); push((0,13.9,166.0),(1.2,1.4,1.1),(0,-.22,.16)); push((0,12.4,169.0),(.9,1.2,1.5),(0,-.05,0)) # nose
push((2.8,11.6,172.0),(2.6,1.6,1.1),(0,-.24,.15)); push((0,11.9,171.5),(1.4,1.4,1.4),(0,-.18,0)); push((0,10.6,175),(4.5,2.5,2.4),(0,.18,0))      # flat brow, round forehead
n=sm((159.0-P[:,2])/3)*sm((P[:,2]-143.5)/5); P[:,0]*=1-.15*n; P[:,1]-=.09*n*(P[:,1]-.5)                # narrower neck
push((5.3,8.0,164.4),(2.0,2.8,2.0),(-.40,-.22,0)); push((3.5,10.8,170.9),(1.8,1.6,.8),(0,-.06,.10))
h=np.clip(P[:,2]-172.5,0,None); P[:,2]-=.07*h; e=np.clip(np.abs(P[:,0])-6.9,0,None)*sm((P[:,2]-163)/2)*sm((174.5-P[:,2])/2); P[:,0]-=sg*.35*e
print('largest move cm',np.linalg.norm(P-A,axis=1).max()); json.dump(np.round(P,5).tolist(),open(sys.argv[-1],'w'))
