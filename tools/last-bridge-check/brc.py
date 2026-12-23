# bridge check: every ending at 24 fps. brc.py [filter]
import sys,re; sys.argv=[sys.argv[0]]+sys.argv[1:]
from nc import *
OY=240000
IN=re.compile
FAR=1426
MARKS=['leftFed','flareHelped','womanHelped','familyHelped','hostHelped','townHelped','paramedicHelped','vetHelped','diggerHelped','hunterHelped','hamHelped','ringerHelped']; BAD=['leftShut','flareWronged','womanWronged','familyWronged','hostWronged']
def proj(f):
    P,L=f['p'],f['l']; d=[L[i]-P[i] for i in range(3)]; q=math.sqrt(sum(v*v for v in d)); F=[v/q for v in d]; rn=math.hypot(F[0],F[1]) or 1; R=[-F[1]/rn,F[0]/rn,0]; U=[F[1]*R[2]-F[2]*R[1],F[2]*R[0]-F[0]*R[2],F[0]*R[1]-F[1]*R[0]]
    if U[2]<0: U=[-v for v in U]
    k=1/math.tan(math.radians(f['fov']/2))
    def scr(p):
        v=[p[i]-P[i] for i in range(3)]; z=sum(v[i]*F[i] for i in range(3))
        return None if z<8 else (k*sum(v[i]*R[i] for i in range(3))/z, ASP*k*sum(v[i]*U[i] for i in range(3))/z, z)
    return scr,k
def one(a):
    ev,c,t,mark,party,actor,car=a; out=[]; env=dict(os.environ,MARK=mark,PARTY=party,ACTOR=actor,NOPUFF='1')
    r=subprocess.run(['./moprev',ev,c,str(t),'check','real',car],capture_output=True,text=True,env=env)
    fr=[json.loads(l) for l in r.stdout.split('\n') if l[:1]=='{']
    if r.returncode or not fr: return a,['CRASH/none %s'%r.stderr[-200:]],0
    seen=set()
    def say(k,m):
        if k not in seen: seen.add(k); out.append(m)
    pf=None; pj={}; start=0; first={}
    for n,f in enumerate(fr):
        T=f['t']; P=f['p']; scr,k=proj(f); held=f['shot']==-1; cut=not pf or pf['shot']!=f['shot']; dark=f['fade']>.97
        if cut: start=n; first={}
        dx,dp=f.get('deck',[0,0]); tn=math.tan(math.radians(dp)); tip=dx+1400*math.cos(math.radians(dp))
        J={}
        for x in f['c']:
            if x['k']=='person' and x['vis'] and 'mv' in x and x['o'][2]>-1500: J[x['id']]=(x,joints(x))
        veh=[x for x in f['c'] if x['k']=='veh' and x['vis']]
        for i,(x,j) in J.items():
            who=x['who']; s,s2=scr(j['head']),scr(j['hips']); vis=any(q and abs(q[0])<1.05 and abs(q[1])<1.1 for q in(s,s2)); wheel=str(x.get('mv')).startswith(('wheel','ride')) or str(x.get('hv')).startswith(('wheel','ride'))
            if n==start: first[i]=(j,vis)
            if n==start+2 and i in first and (first[i][1] or vis) and not dark and not wheel:
                dz=math.dist(first[i][0]['head'],j['head'])
                if dz>45: say(('pop',i,f['shot']),f'{T:.2f}s POP {who} {dz:.0f} cm in 2 frames, shot {f["shot"]} {x["mv"]}')
            if not cut and vis and not dark and not wheel:
                if i not in pj: say(('app',i,f['shot']),f'{T:.2f}s APPEARS {who} shot {f["shot"]}')
                else:
                    b=pj[i]; dd=max(math.dist(b[1]['hips'],j['hips']),math.dist(b[1]['head'],j['head']))
                    if dd>27: say(('jump',i,f['shot']),f'{T:.2f}s JUMP {who} {dd:.0f} cm in a frame, shot {f["shot"]} {x["mv"]}')
                    mv=math.dist(b[0]['o'][:2],x['o'][:2])*24
                    if mv>60 and x.get('ww',1)<.12 and x['mv'] not in('leap','caught','land_arm','cling','pulled_up'): say(('slide',i,f['shot']),f'{T:.2f}s SLIDE {who} {mv:.0f} cm/s shot {f["shot"]} {x["mv"]}')
            if not cut and i in pj and not vis: pass
            if vis and not dark and not wheel:
                X,Y=x['o'][0],x['o'][1]-OY; z=x['o'][2]
                g=0 if X<max(-16,dx) or X>=FAR else max(0,(X-dx)*tn) if X<tip and abs(Y)<305 else (0 if dp<3 and X<FAR else -430)
                if x['mv'] not in('leap','cling','pulled_up','caught','haul') and abs(z-g)>9: say(('gnd',i,f['shot']),f'{T:.2f}s GROUND {who} z {z:.0f} ground {g:.0f} at {X:.0f},{Y:.0f} shot {f["shot"]} {x["mv"]}')
                for kk,p in j.items():
                    # hut walls, posts, raised deck
                    px,py,pz=p[0],p[1]-OY,p[2]
                    if px>dx-6 and px<tip and abs(py)<318 and pz<(px-dx)*tn-6-(12 if kk[:2]=='ft' else 0)+0 and pz>(px-dx)*tn-105 and x['mv'] not in('cling','caught','pulled_up'): say(('deck',i,f['shot']),f'{T:.2f}s IN DECK {who} {kk} {px:.0f},{py:.0f},{pz:.0f} deck {dp:.1f} shot {f["shot"]} {x["mv"]}')
                    for q in((-335,-325,-645,-395),(-335,-55,-646,-634),(-328,-196,-406,-394),(-92,-55,-406,-394),(-65,-55,-645,-395)):
                        if q[0]-3<px<q[1]+3 and q[2]-3<py<q[3]+3 and pz<244 and not(q==(-65,-55,-645,-395) and 96<pz<194 and -591<py<-449): say(('wall',i,f['shot']),f'{T:.2f}s IN WALL {who} {kk} {px:.0f},{py:.0f},{pz:.0f} shot {f["shot"]} {x["mv"]}')
                    for sx in(-74,-20):
                        for sy in(-352,352):
                            if abs(px-sx)<13 and abs(py-sy)<15: say(('post',i,f['shot']),f'{T:.2f}s IN POST {who} {kk} shot {f["shot"]} {x["mv"]}')
                    if pz<-435 : pass
                for v in veh:
                    own=near(v,f)
                    for kk,p in j.items():
                        h=inside(p,v,BOX[car if own else 'minivan'])
                        if h: say(('veh',i,f['shot']),f'{T:.2f}s IN VEHICLE {who} {kk} {h[0]:.0f},{h[1]:.0f} shot {f["shot"]}'); break
            if s and not dark:
                gg=min(math.dist(j['head'],P),math.dist(j['hips'],P)+0)
                if gg<42 and abs(s[0])<1.2: say(('near',i,f['shot']),f'{T:.2f}s CAMERA {gg:.0f} cm from {who} shot {f["shot"]}')
            if held and s and s2 and abs(s[0])<.95 and s[2]<1500 and abs(s2[1])<1.0:
                top=s[1]+ASP*k*13/s[2]
                if top>1.0: say(('cut',i),f'HEAD CUT {who} top {top:.2f} held')
        ids=list(J)
        if not dark:
            for a_ in range(len(ids)):
                for b_ in range(a_+1,len(ids)):
                    A,B=J[ids[a_]],J[ids[b_]]; g=math.dist(A[1]['hips'],B[1]['hips']); q=scr(A[1]['hips'])
                    if g<30 and q and abs(q[0])<1.1 and not str(A[0]['mv']).startswith(('wheel','ride')) and not str(B[0]['mv']).startswith(('wheel','ride')): say(('hip',a_,b_),f'{T:.2f}s OVERLAP {A[0]["who"]}/{B[0]["who"]} {g:.0f} cm shot {f["shot"]}')
        # camera inside things
        X,Y,Z=P[0],P[1]-OY,P[2]
        if X>dx and X<tip and abs(Y)<318 and (X-dx)*tn-105<Z<(X-dx)*tn+2 and not dark: say(('cd',f['shot']),f'{T:.2f}s CAMERA IN DECK shot {f["shot"]}')
        for v in veh:
            if inside(P,v,BOX[car if near(v,f) else 'minivan'],4) and not dark: 
                h=inside(P,v,BOX[car if near(v,f) else 'minivan'],4)
                if not(near(v,f) and (Z-v['o'][2]>95 or abs(dp)>12)): say(('cv',f['shot']),f'{T:.2f}s CAMERA IN VEHICLE {h} shot {f["shot"]}')
        pj=J; pf=f
    return a,out,len(fr)
def jobs(flt):
    EV={x['id']:x for x in walk(json.loads(open('/home/claude/whiteout-road/data/events.json',encoding='utf-8-sig').read()))}
    ps=['walt,mara,dale','dale','walt,mara,dale,irene,toby']; n=0
    for ev in('x_narrows','x_narrows_hold'):
        for m in MARKS+BAD: 
            yield (ev,'-',0,m,ps[n%3],'dale','minivan' if n%2 else 'snowplow'); n+=1
        yield (ev,'-',0,'','walt,mara','walt','minivan')
        for c in EV[ev]['choices']:
            for i,o in enumerate(c['outcomes']):
                iff=o.get('if') or {}
                for car in('minivan','snowplow'):
                    for p in ps+['']:
                        if p=='' and (iff.get('minCompanions') or c['id'] in('offer','order','stay')): continue
                        if p and iff.get('maxCompanions')==0: continue
                        n+=1; bad=c['id'] in('own','force','stay_with','jam'); fr=c['id'] in('thank','together','leap')
                        m=(BAD if bad else MARKS)[n%(5 if bad else 12)] if bad or fr else ('' if ev=='x_narrows' else BAD[n%5])
                        for ac in(['dale'] if 'toby' not in p else ['dale','toby']): yield (ev,c['id'],i,m,p,ac,car)
def walk(o):
    if isinstance(o,list):
        for v in o: yield from walk(v)
    elif isinstance(o,dict):
        if o.get('id') in('x_narrows','x_narrows_hold') and 'choices' in o: yield o
        else:
            for v in o.values(): yield from walk(v)
if __name__=='__main__':
    L=[a for a in jobs(None) if len(sys.argv)<2 or re.search(sys.argv[1],' '.join(map(str,a)))]; ok=0
    with ProcessPoolExecutor(4) as X:
        for a,o,n in X.map(one,L):
            if o: print(*a,n); [print('    ',x) for x in o[:12]]
            else: ok+=1
    print(len(L),'scenes',ok,'clean')
