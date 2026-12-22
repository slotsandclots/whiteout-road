from parts import *
reset(); J=np.load(WORK+'pants_sim.npz'); A,R,w=J['A'],J['R'],J['wj']; F=[tuple(dict.fromkeys(f)) for f in J['F'].tolist()]
R,bd,be=lap(R,F,5,.5); R=np.where(bd[:,None],lap(R,F,25,.5)[0],R); R=lap(R,F,1,.4)[0]; 
if (normals(R,F)*np.c_[R[:,0]-np.sign(R[:,0])*.12,R[:,1]+.02,0*R[:,0]]).sum()<0: F=[f[::-1] for f in F]
JZ=np.load(WORK+'part_jacket.npz'); JF=[tuple(dict.fromkeys(f)) for f in JZ['F'].tolist()]; arms=pose({'upperarm_l':((0,1,0),28),'upperarm_r':((0,1,0),-28),'lowerarm_l':((0,1,0),-4),'lowerarm_r':((0,1,0),4)})
from mathutils.bvhtree import BVHTree
nk=len(JZ['P'])//2                                     # outer layer of the jacket only
for M_ in(None,arms):                                    # stay under the jacket in both arm poses
    JP=JZ['P'] if M_ is None else skin(JZ['P'],JZ['W'],M_); bv=BVHTree.FromPolygons([tuple(p) for p in JP[:nk]],[f for f in JF if max(f)<nk])
    for _ in range(2):
        for i in np.nonzero((A[:,2]>.875)&~((A[:,1]<0)&(np.abs(A[:,0])<.105)))[0]:
            q,nn,_x,d=bv.find_nearest(Vector(R[i])); sd=(Vector(R[i])-q).dot(nn)
            if sd>-.012 and d<.06: R[i]-=np.array(nn)*(sd+.012)
        R=np.where((A[:,2]>.86)[:,None],lap(R,F,2,.4)[0],R)
mid=(np.abs(R[:,0])<.012)&(np.abs(R[:,1]+.02)<.09)&(R[:,2]<.95)&(A[:,2]>.55); web=R[mid,2].min() if mid.any() else 9; L_=V[int(D['sizes'][0]):int(D['sizes'][:2].sum())]; cr=L_[(np.abs(L_[:,0])<.008)&(L_[:,2]>.5),2].min()-.004+(.07 if WHO=='walt' else .07 if WHO=='dale' else 0); print('crotch cloth',round(web,3),'body',round(cr,3))
lift=max(0,cr-web); R[:,2]+=lift*np.exp(-(R[:,0]/.040)**2)*np.clip((cr+.12-R[:,2])/(.12+lift),0,1)*(R[:,2]>web-.12); A=A.copy()       # the cloth between the thighs goes up to where the legs part
R=trouser_folds(A,R,F,1.5*np.clip((1.0-A[:,2])/.04,0,1)); n=normals(R,F); hemd=A[:,2]-.055; R2=R+n*(.0016*np.clip(1-np.abs(hemd-.014)/.016,0,1)**.5)[:,None]
fc=np.array([A[list(f)].mean(0) for f in F]); sx=fc[:,0]>0; lx=np.interp(fc[:,2],[.05,.5,.93],[.141,.123,.10]); yy=np.interp(fc[:,2],[.05,.5,.93,1.08],[.02,-.02,-.02,-.03]); reg=sx*2+(fc[:,1]<yy)
uv=unwrap(R2,F,reg); d0=hemd[np.array([f[0] for f in F])]
TOP={'irene':.62,'vivian':.47}.get(WHO)
if TOP:       # nothing under a closed long coat, so nothing can come through it
    kf=np.array([A[list(f),2].max()<TOP for f in F]); cor=np.cumsum([0]+[len(f) for f in F]); uv_=np.concatenate([uv[cor[i]:cor[i+1]] for i in np.nonzero(kf)[0]]); F_=[f for f,k in zip(F,kf) if k]; u_=np.unique(np.concatenate([np.array(f) for f in F_])); ix={int(i):k for k,i in enumerate(u_)}; X=thick(R2[u_],[tuple(ix[i] for i in f) for f in F_],uv_,w[u_],.0035,d0[kf]<.05)
else: X=thick(R2,F,uv,w,.0035,d0<.05)
store('pants',X[0],X[1],X[2],X[3],'M_%s_Pants'%WHO.title()); print('pants',len(X[0]),sum(len(f)-2 for f in X[1]))
SZ=2048; ax=np.abs(A[:,0]); sidey=A[:,1]-np.interp(A[:,2],[.05,.5,.93,1.08],[.02,-.02,-.02,-.03])
(p,sd),mask,tx=raster(uv,F,[A,sidey],SZ); x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]; lxx=np.interp(z,[.05,.5,.93],[.141,.123,.10]); outer=x>lxx
L=lambda d,at:np.exp(-((d-at)/.0011)**2); 
sm=np.where((z<1.02),np.abs(sd),1); front=y<-.02
wb=np.maximum(L(z,1.036),L(z,1.042)); hem=np.maximum(L(z,.079),L(z,.073)); inn=np.where(~outer,1,0)
knee=front&(z<.665)&(z>.395)&(WHO=='walt'); kn=np.maximum.reduce([np.where(front,np.maximum(L(z,.66),L(z,.654)),0),np.where(front,np.maximum(L(z,.40),L(z,.406)),0)])     # double knee panel
kn=kn*(np.abs(sd)>.012)*(WHO=='walt'); pk=np.where(front&outer,np.maximum(L(z-1.6*(x-.17),.985),L(z-1.6*(x-.17),.976)),0)*(z>.94)*(z<1.034); fly=np.where(front&(p[...,0]>0),L(np.where(z>.905,x,np.hypot(x,z-.905)),.034),0)*(z>.872)*(z<1.03)
backp=np.where((y>.06),np.maximum(L(np.maximum(np.abs(x-.095)/.062,np.abs(z-.93)/.075)*.07,.069),0),0)
ln=np.maximum.reduce([np.where(sm<.5,np.maximum(L(sm,.003),L(sm,.009)),0)*outer,wb,hem,kn,pk,fly,backp]); g=np.exp(-(sm/.0013)**2); cs=np.where((np.abs(p[...,0])<.02)&(z>.80),np.abs(p[...,0]-.001),1); g=np.maximum(g,np.exp(-(cs/.0013)**2)); ln=np.maximum(ln,np.where(z<.875,L(cs,.004),0))
th=noise(SZ,.7,21,(.7,3)); pu=noise(SZ,12,22)*np.clip(np.exp(-sm/.02)+np.exp(-np.abs(z-.07)/.02),0,1); fade=np.clip(np.exp(-((z-.53)/.09)**2-((x-lxx)/.045)**2)*front*.8+.5*np.exp(-((z-.78)/.12)**2-((x-lxx)/.05)**2)*front+.12*noise(SZ,60,23),0,1)
dirt=np.clip(np.exp(-(z-.05)/.09)*.8+.25*np.clip(noise(SZ,35,24),0,2)*(z<.6),0,1)
base,pale=[np.array(c) for c in {'walt':((.022,.027,.036),(.085,.095,.11)),'toby':((.036,.058,.098),(.19,.25,.32)),'dale':((.040,.032,.022),(.11,.092,.066)),'mara':((.012,.125,.130),(.06,.24,.24)),'player':((.040,.040,.043),(.12,.12,.125))}.get(WHO,((.018,.018,.020),(.05,.05,.055)))]; col=base*(1+.16*th+.10*noise(SZ,90,25))[...,None]+(pale-base)*({'walt':.20,'toby':.34}.get(WHO,.25)*fade+.10*np.clip(pu,0,1))[...,None]; col=col+(np.array([.055,.045,.036])-col)*(.5*dirt)[...,None]
st=ln*(np.sin((p.sum(-1))*2*np.pi/.0042)>-.3); col=col*(1-.5*g-.25*ln)[...,None]+np.array([.20,.13,.06])*.45*st[...,None]
save(WHO.title()+'_Pants',col,.00009*th-.0008*ln-.0014*g+.0003*pu+.0006*knee,np.clip(.9-.05*fade,0,1),tx)
