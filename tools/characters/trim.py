"""What every coat needs after draping: ordered edges, skin weights, and tools for collars, plackets, pockets, buttons and fur. Works on the draped shape, arms down; put() turns pieces back to the A-pose."""
from parts import *
from mathutils.bvhtree import BVHTree
def loops_of(be):
    nb={}
    for a,b in be: nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
    out=[];seen=set()
    for s in nb:
        if s in seen: continue
        L=[s];seen.add(s)
        while True:
            q=[x for x in nb[L[-1]] if x not in seen]
            if not q: break
            L.append(q[0]);seen.add(q[0])
        out.append(np.array(L))
    return out
def open_cuffs(A,R,F,at=.86):
    """a sleeve the simulation left closed over the hand is cut off at the wrist"""
    E_,H_=B[bi('lowerarm_l')][:3,3],B[bi('hand_l')][:3,3]; d=(H_-E_)/np.linalg.norm(H_-E_); q=np.c_[np.abs(A[:,0]),A[:,1:]]; t=(q-E_)@d-np.linalg.norm(H_-E_)*at; off=np.linalg.norm(q-E_-((q-E_)@d)[:,None]*d,axis=1)
    from collections import Counter
    c=Counter(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in F for i in range(len(f))); b=np.array([k for k,n in c.items() if n==1]); 
    if (np.abs(q[b[:,0],2]-H_[2])<.12).any(): return A,R,F
    G=[f for f in F if not(t[list(f)].mean()>0 and off[list(f)].mean()<.085 and q[list(f),0].mean()>E_[0])]; print('cuffs opened',len(F)-len(G)); u=np.unique(np.concatenate([np.array(f) for f in G])); ix={int(i):k for k,i in enumerate(u)}; return A[u],R[u],[tuple(ix[i] for i in f) for f in G]
SEATED={'player':4.} if os.environ.get('SEAT') else {}          # UNFINISHED, off unless SEAT=1: who gets a second shape for sitting, and how stiff their coat falls then. The front of the skirt still sinks into the thighs
class Coat:
    def __init__(s):
        J=np.load(WORK+'coat_sim.npz'); s.arms=J['arms']; A,R=J['A'],J['R']; F=[tuple(dict.fromkeys(f)) for f in J['F'].tolist()]; A,R,F=open_cuffs(A,R,F); NS,NP=int(D['sizes'][0]),int(D['sizes'][1])
        os_=on_sleeve(A,F); w=sleeve_weights(R,A,F,J['Q'],NS,os_); hip=B[bi('thigh_l')][2,3]; s.S,s.E,s.H,s.N=[B[bi(b)][:3,3] for b in('upperarm_l','lowerarm_l','hand_l','neck_01')]
        MA=WHO in('mara','player'); k=np.clip((hip+(.13 if MA else .10)-A[:,2])/(.13 if MA else .22),0,1)*(np.abs(A[:,0])<(.46 if WHO=='player' else .36))*(1-np.clip(os_*2,0,1)); k=k*k*(3-2*k); L=slice(NS,NS+NP); WL=W[L].copy()
        for a_ in('_l','_r'): WL[:,bi('thigh'+a_)]+=WL[:,bi('calf'+a_)]; WL[:,bi('calf'+a_)]=0      # a skirt doesn't bend at the knee
        wl=smooth_weights(R,*((40,.045) if MA else (90,.105)),cKDTree(V[L]),WL)
        h_=np.clip(.5+R[:,0]/(.32 if WHO=='dale' else .15),0,1); h_=h_*h_*(3-2*h_); lg=[wl[:,bi('thigh'+a_)]+sum(wl[:,bi('thigh_twist_0%d%s'%(i_,a_))] for i_ in(1,2)) for a_ in('_l','_r')]; g_=np.clip((hip-.02-A[:,2])/.12,0,1)[:,None]; tot=lg[0]+lg[1]; wl=wl*(1-g_); tot=tot*(1-g_[:,0])+g_[:,0]      # between the legs the cloth changes over evenly from one to the other, or it tears behind the knee
        for a_ in('_l','_r'):
            for b_ in('thigh','thigh_twist_01','thigh_twist_02'): wl[:,bi(b_+a_)]=0
        cf=(1. if WHO=='irene' else .85)*np.clip((B[bi('calf_l')][2,3]+(.150 if WHO=='irene' else .035)-A[:,2])/.13,0,1); cf=cf*cf*(3-2*cf)*np.clip((.9 if WHO=='irene' else .45)-R[:,1]/.12,.3,1)          # a coat past the knee hangs down from it when seated
        for a_,q_ in(('_l',h_),('_r',1-h_)): wl[:,bi('thigh'+a_)]=tot*q_*(1-cf); wl[:,bi('calf'+a_)]=tot*q_*cf
        s.w=w*(1-k[:,None])+wl*k[:,None]       # the skirt of a long coat goes with the legs
        if WHO=='irene':      # her arms came out of the sleeves while the coat fell: below the shoulder the sleeve follows the arm from its start shape, with folds of its own
            q=np.c_[np.abs(A[:,0]),A[:,1:]]; dr=(s.E-s.S)/np.linalg.norm(s.E-s.S); al=(q-s.S)@dr; m=on_sleeve(A,F)*np.clip((al-.03)/.14,0,1); m=(m*m*(3-2*m))[:,None]; nn=normals(A,F); nn=nn if (nn*(A-A.mean(0))).sum()>0 else -nn; an=np.arctan2(A[:,1]-s.E[1],A[:,2]-1.2); el=np.linalg.norm(s.E-s.S); fo=.0050*np.maximum(0,np.sin(al*2*np.pi/.055+1.6*np.sin(an+A[:,0]*5)))**1.5*np.exp(-((al-el)/.10)**2)+.0030*np.sin(al*70+an*2); R=R*(1-m)+skin(A+nn*(.004+fo)[:,None],w,s.arms)*m
        s.R,bd,be=lap(R,F,{'irene':14,'vivian':9,'mara':9,'player':6}.get(WHO,3),.5 if WHO!='dale' else .4); s.A=lap(A,F,10,.5)[0]; s.R=np.where(bd[:,None],lap(s.R,F,10,.5)[0],s.R); s.F=F
        s.R=sleeve_folds(A,s.R,F,{'dale':1.25,'vivian':.9,'player':1.1}.get(WHO,1.),{'dale':1.5,'player':.9}.get(WHO,1.))
        if (normals(s.R,F)*(s.R-s.R.mean(0))).sum()<0: s.F=[f[::-1] for f in F]
        s.n=normals(s.R,s.F); lo=[l for l in loops_of(be) if len(l)>14]; c=[s.A[l].mean(0) for l in lo]; s.neck=lo[int(np.argmax([q[2] for q in c]))]; s.neckP=s.R[s.neck].copy(); s.hem=lo[int(np.argmin([q[2] for q in c]))]; s.cuffs=[l for l,q in zip(lo,c) if abs(q[0])>.28]; print('edges',[(len(l),q.round(2).tolist()) for l,q in zip(lo,c)])
        d=lambda l:cKDTree(s.R[l]).query(s.R)[0]; s.dH,s.dN,s.dC=d(s.hem),d(s.neck),np.minimum(*[d(l) for l in s.cuffs])
        aw=s.w[:,[i for i,b in enumerate(BN) if b.startswith(('upperarm','lowerarm','hand'))]].sum(1); s.body=np.nonzero(aw<.4)[0]; s.tb=cKDTree(s.R[s.body]); s.surf=cKDTree(s.R); s.refresh(aw)
        q=np.c_[np.abs(s.A[:,0]),s.A[:,1:]]; s.dr=(s.E-s.S)/np.linalg.norm(s.E-s.S); s.along=(q-s.S)@s.dr; s.L=[]; s.close=1.
    def open_front(s,width):
        """cuts the front open along clean lines; width(z): half the gap at that height"""
        K=np.c_[s.R,s.A,s.w,s.dH,s.dN,s.dC,s.along]; f=np.abs(s.R[:,0])-width(s.R[:,2]); f=np.where(s.R[:,1]>s.N[1]-.02,.2,f); f=np.where(np.abs(f)<.0012,0,f); rows=list(K); cut={}; out=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in cut: t_=f[a]/(f[a]-f[b]); cut[k]=len(rows); rows.append(K[a]*(1-t_)+K[b]*t_)
            return cut[k]
        for g in s.F:
            if all(f[i]>=0 for i in g) : out.append(g); continue
            if all(f[i]<=0 for i in g): continue
            q=[]
            for a,b in zip(g,g[1:]+g[:1]):
                if f[a]>=0: q.append(a)
                if f[a]*f[b]<0: q.append(mid(a,b))
            q=list(dict.fromkeys(q))
            if len(q)==5: out+=[(q[0],q[1],q[2]),(q[0],q[2],q[3],q[4])]
            elif len(q)>2: out.append(tuple(q))
        K=np.array(rows); u=np.unique(np.concatenate([np.array(g) for g in out])); ix={int(i):k for k,i in enumerate(u)}; s.F=[tuple(ix[i] for i in g) for g in out]; K=K[u]; ns=u; old=s.neck; m=s.w.shape[1]
        s.R,s.A,s.w,s.dH,s.dN,s.dC,s.along=K[:,:3],K[:,3:6],K[:,6:6+m],K[:,6+m],K[:,7+m],K[:,8+m],K[:,9+m]; s.dO=np.abs(s.R[:,0])-width(s.R[:,2]); s.dO=np.where(s.R[:,1]>s.N[1]-.02,.3,s.dO)
        s.n=normals(s.R,s.F); s.neckR=s.neckR if hasattr(s,'neckR') else None; aw=s.w[:,[i for i,b in enumerate(BN) if b.startswith(('upperarm','lowerarm','hand'))]].sum(1); s.body=np.nonzero(aw<.4)[0]; s.tb=cKDTree(s.R[s.body]); s.surf=cKDTree(s.R); s.refresh(aw)
    def tuck(s,p,gap=.010):
        """keeps something worn underneath inside the closed coat"""
        bv=s.shut if hasattr(s,'shut') else BVHTree.FromPolygons([tuple(q) for q in s.R],s.F); p=p.copy()
        for i in range(len(p)):
            h,n,_,d=bv.find_nearest(Vector(p[i])); sd=(Vector(p[i])-h).dot(n)
            g=gap+.009*min(1,max(0,(abs(p[i][0])-.088)/.03))
            if sd>-g and d<.06: p[i]-=np.array(n)*(sd+g)
        return p
    def refresh(s,aw=None):
        if aw is not None: s.bf=[f for f in s.F if aw[list(f)].max()<.4]
        s.bv=BVHTree.FromPolygons([tuple(p) for p in s.R],s.bf)
    def near(s,p): d,i=s.tb.query(p,10); w=1/(d+.006); w=(s.w[s.body[i]]*w[...,None]).sum(1); return w/w.sum(1,keepdims=True)
    def out(s,p,off,k=6):
        d,i=s.surf.query(p,k); w=1/(d+1e-4); w/=w.sum(1,keepdims=True); q=(s.R[i]*w[...,None]).sum(1); m=(s.n[i]*w[...,None]).sum(1); m/=np.linalg.norm(m,axis=1,keepdims=True); return p+m*np.maximum(0,off-((p-q)*m).sum(1))[:,None]
    def hit(s,x,z,off=0,back=False):
        g=-1 if back else 1; h=s.bv.ray_cast(Vector((x,-.7*g,z)),Vector((0,g,0))); 
        if not h[0] and hasattr(s,'shut') and not back: h=s.shut.ray_cast(Vector((x,-.7*g,z)),Vector((0,g,0)))
        if not h[0] and abs(x)>.02: return s.hit(x*.965,z,off,back)
        assert h[0],('no cloth at',x,z); n=np.array(h[1]); n=n if n[1]*g<0 else -n; return np.array(h[0])+n*off,n
    def region(s):
        """panels for the UV map: sleeves, front, back"""
        fc=np.array([s.A[list(f)].mean(0) for f in s.F]); al=(np.c_[np.abs(fc[:,0]),fc[:,1:]]-s.S)@s.dr; sl=(al>.035)&(np.abs(fc[:,0])>s.S[0]+.015); yp=np.interp(np.abs(fc[:,0]),[s.S[0],s.E[0],s.H[0]],[.02,.02,s.H[1]+.02]); s.sl=sl; return np.where(sl,2+2*(fc[:,0]>0)+(fc[:,1]<yp),6+(fc[:,1]<.005)*1)
    def ring(s,a):
        C=s.neckP; g=np.arctan2(C[:,0],-(C[:,1]-s.N[1]+.004)); o=np.argsort(g); C,g=C[o],g[o]; aa=np.r_[g-2*np.pi,g,g+2*np.pi]; CC=np.vstack([C]*3); CC=np.stack([gf(CC[:,i],4) for i in range(3)],1); q=np.stack([np.interp(a,aa,CC[:,i]) for i in range(3)],1); c0=np.array([0,s.N[1]-.006]); q[:,:2]=c0+(q[:,:2]-c0)*s.close; return q
    def sweep(s,a,prof): c=s.ring(a); rad=np.c_[np.sin(a),-np.cos(a),0*a]; return np.array([[c[i]+rad[i]*p[0]+[0,0,p[1]] for p in prof(a[i])] for i in range(len(a))])
    def sheet(s,Q,rect,wrap=False,t=None,lift=None,w=None,keep=True):
        """a grid of points as cloth; rect: its place on the texture; t: thickness, none for a closed shape"""
        nu,nv=Q.shape[:2]; p=Q.reshape(-1,3)
        if lift is not None:            # lifted off the coat as one piece of cloth: point by point it would tear
            for k_ in range(3): e_=(s.out(p,lift)-p).reshape(nu,nv,3); e_=np.stack([gf(e_[...,i],(2.2,.8),mode='nearest') for i in range(3)],-1).reshape(-1,3)*1.12; p=p+e_
        f=grid(nu,nv,wrap); q=normals(p,f)
        d,i=s.surf.query(p); side=(q*(p-np.array([0,.01,0])*1.)*[1,1,.0]).sum()
        if side<0: f=[x[::-1] for x in f]
        U=np.array([(rect[0]+rect[2]*(x//nv)/(nu-1),rect[1]+rect[3]*(x%nv)/(nv-1)) for g in f for x in g]); w=s.near(p) if w is None else np.repeat(w,len(p),0); X=thick(p,f,U,w,t) if t else (p,f,U,w)
        if keep: s.L.append(X)
        return X
    def closed(s,Q):
        """rounds off and shuts both ends of a sweep"""
        Q=Q.copy(); m=len(Q)-1; d0=Q[0].mean(0)-Q[6].mean(0); d1=Q[m].mean(0)-Q[m-6].mean(0); d0/=np.linalg.norm(d0); d1/=np.linalg.norm(d1); c0,c1=Q[3].mean(0),Q[m-3].mean(0); p0,p1=Q[3].copy(),Q[m-3].copy()
        for i,k,e in((0,.02,.0105),(1,.55,.0100),(2,.80,.0085),(3,.94,.0068)): Q[i]=c0+(p0-c0)*k+d0*e; Q[m-i]=c1+(p1-c1)*k+d1*e
        return Q
    def tube(s,p,rr,rect,ns=8,sq=1.,w=None):
        p=np.array(p,float); tt=np.gradient(p,axis=0); tt/=np.linalg.norm(tt,axis=1,keepdims=True); u=np.cross(tt,[0,1,.3]); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(tt,u); rr=np.broadcast_to(rr,len(p)); G=np.array([[p[i]+rr[i]*(u[i]*math.cos(q)+v[i]*sq*math.sin(q)) for q in np.arange(ns)*2*np.pi/ns] for i in range(len(p))]).reshape(-1,3)
        f=[(i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j) for i in range(len(p)-1) for j in range(ns)]
        if (normals(G,f)*(G-p.repeat(ns,0))).sum()<0: f=[x[::-1] for x in f]
        U=np.array([(rect[0]+rect[2]*((x%ns)/ns),rect[1]+rect[3]*(x//ns)/(len(p)-1)) for g in f for x in g]); s.L.append((G,f,U,s.near(G) if w is None else np.repeat(w,len(G),0)))
    def patch(s,cx,cz,wd,h,off,rect,t=.0045,shape=lambda u,v:(u,v),n=13,puff=0,back=False):
        """a pocket or flap laid on the front; puff: how far a full pocket stands out"""
        P=np.zeros((n,n,3)); N=np.zeros((n,n,3))
        for i in range(n):
            for j in range(n): u,v=shape(i/(n-1)*2-1,j/(n-1)*2-1); P[i,j],N[i,j]=s.hit(cx+u*wd/2,cz+v*h/2,0,back)
        for _ in range(4): P[1:-1,1:-1]=.5*P[1:-1,1:-1]+.125*(P[2:,1:-1]+P[:-2,1:-1]+P[1:-1,2:]+P[1:-1,:-2])
        N=np.stack([gf(N[...,i],2,mode='nearest') for i in range(3)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); e=np.linspace(-1,1,n); b=((1-np.abs(e)**4)[:,None]*(1-np.abs(e)**4)[None])**.6; P=P+N*(off+puff*b)[...,None]
        g=P.reshape(-1,3); f=grid(n,n); 
        if (normals(g,f)*N.reshape(-1,3)).sum()<0: f=[x[::-1] for x in f]
        U=np.array([(rect[0]+rect[2]*(x//n)/(n-1),rect[1]+rect[3]*(x%n)/(n-1)) for q in f for x in q]); s.L.append(thick(g,f,U,s.near(g),t+puff*.0)); return P
    def top(s,rect,low,wide=.17,slack=.003):
        """what is worn under the coat, only where the open neck shows it"""
        NS=int(D['sizes'][0]); P=np.load(WORK+'coat_sim.npz')['Q'][:NS].copy(); f=[tuple(int(i) for i in t) for t in T[(T<NS).all(1)] if V[t,2].min()>low and np.abs(V[t,0]).max()<wide]; u=np.unique(np.array(f)); ix={int(i):k for k,i in enumerate(u)}; f=[tuple(ix[i] for i in t) for t in f]; p=P[u]; p=p+normals(p,f)*slack
        allbv=s.shut if hasattr(s,'shut') else BVHTree.FromPolygons([tuple(q) for q in s.R],s.F); top_=s.neckP[:,2].min()
        for i in range(len(p)):
            h,n,_,d=allbv.find_nearest(Vector(p[i])); sd=(Vector(p[i])-h).dot(n)
            if sd>-.010 and d<.05 and p[i][2]<top_-.01: p[i]-=np.array(n)*(sd+.010)
        x,z=V[u,0],V[u,2]; U=np.c_[rect[0]+rect[2]*np.clip(x/wide*.5+.5,0,1),rect[1]+rect[3]*np.clip((z-low)/(V[:NS,2].max()-low),0,1)]; s.L.append((p,f,U[np.array([i for t in f for i in t])],W[u]))
    def knit_cuffs(s,rect,past=.022,up=.085,room=1.):
        J=np.load(WORK+'coat_sim.npz')['Q']; a_,b_=np.cumsum(D['sizes'])[1:3]; s.L+=wrist_cuffs(J[a_:b_],s.arms,rect,past,up,room)
    def disc(s,c,n,r,h,uv,ks=14):
        n=n/np.linalg.norm(n); a=np.cross(n,[0,0,1.]); a/=np.linalg.norm(a); b=np.cross(n,a); P=[c+n*h*.7]
        for rr,hh in((.62,h*.7),(.80,h),(1,h*.6),(1,-.001)):
            for k in range(ks): th=2*np.pi*k/ks; P.append(c+n*hh+(a*math.cos(th)+b*math.sin(th))*r*rr)
        f=[(0,1+(k+1)%ks,1+k) for k in range(ks)]+[(1+q*ks+k,1+q*ks+(k+1)%ks,1+(q+1)*ks+(k+1)%ks,1+(q+1)*ks+k) for q in range(3) for k in range(ks)]; P=np.array(P)
        if normals(P,f)[0]@n<0: f=[x[::-1] for x in f]
        s.L.append((P,f,np.tile(uv,(sum(map(len,f)),1)),s.near(P)))
    def fur(s,P,N,mask,n,length,rect,seed=1,width=.0022,down=.5,segs=2):
        """short ribbons growing out of a piece"""
        from face_sculpt import strands
        p,f,u,r=strands(P,N,None,mask,n,lambda q:length,lambda q,m:(0,0,-1),seed,width,segs,1.2,.004,down); u=np.c_[rect[0]+rect[2]*u[:,0],rect[1]+rect[3]*u[:,1]]; s.L.append((p,f,u[np.array([x for q in f for x in q])],s.near(P)[r]))
    def put(s,uv,t=.0055,inner=.06,name=None,cloth=None):
        """turns everything back to the A-pose and stores it as part_jacket and part_jackettrim"""
        N=WHO.title(); dO=s.dO/2.6 if hasattr(s,'dO') else s.dH; keep=np.array([min(s.dH[list(f)].min(),s.dC[list(f)].min(),s.dN[list(f)].min(),dO[list(f)].min()) for f in s.F])<inner; X=thick(s.R,s.F,uv,s.w,t,keep); Pa=skin(X[0],X[3],s.arms,True); Pa=armpit(Pa,np.vstack([s.A,s.A-normals(s.A,s.F)*t]),s.F,None); dr=None
        if WHO in SEATED: import seat; dr=seat.drape(s,SEATED[WHO])
        store('jacket',Pa,X[1],X[2],X[3],'M_%s_Jacket'%N,None if dr is None else seat.shapes(s,dr,X[0],X[3],Pa))
        T_=concat(s.L); Ta=skin(T_[0],T_[3],s.arms,True); store('jackettrim',Ta,T_[1],T_[2],T_[3],'M_%s_JacketTrim'%N,None if dr is None else seat.shapes(s,dr,T_[0],T_[3],Ta)); print('jacket',sum(len(f)-2 for f in X[1]),'trim',sum(len(f)-2 for f in T_[1]))
def ribs(C_,H,xx,yy,rect,col,n=26):
    """paints the inner cuffs"""
    m=(xx>=rect[0]-.004)&(xx<=rect[0]+rect[2]+.004)&(yy>=rect[1]-.004)&(yy<=rect[1]+rect[3]+.004); r=np.sin((xx-rect[0])/rect[2]*2*np.pi*n); C_[m]=(np.array(col)*(1+.32*r)[...,None])[m]; H[m]=(.0005*r)[m]
def stitch(d,at,w=.0011): return np.exp(-((d-at)/w)**2)
