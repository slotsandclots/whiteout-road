# night check: every ending at 24 fps with a given car and camp. nc.py car[,car] camp[,camp] [scene ...]
import sys,json,math,subprocess,os,functools
sys.path.insert(0,'/home/claude/whiteout-road/tools/anim'); sys.dont_write_bytecode=True
import check_game_moves as G
from concurrent.futures import ProcessPoolExecutor
MV=json.load(open('/home/claude/whiteout-road/data/moves_moments.json'))
BOX={'minivan':[(-245,120,98,0,178),(120,245,95,0,112)],'snowplow':[(-308,272,122,0,248),(272,480,112,0,306),(480,645,95,0,214),(640,775,190,0,125)],'pickup':[(-300,-60,98,0,115),(-60,110,98,0,192),(110,262,95,0,118)]}
ASP=2.39
STAND=dict(hips=[0,0,94],neck=[0,2,148],head=[0,5,163],hpL=[9,0,91],hpR=[-9,0,91],knL=[10,4,50],knR=[-10,4,50],ftL=[11,0,9],ftR=[-11,0,9],haL=[23,8,92],haR=[-23,8,92])
KEY=('hips','head','knL','knR','ftL','ftR','haL','haR')
@functools.lru_cache(200000)
def mvq(n,t,mir):
    q=G.pose(MV[n]['tracks'],max(0,min(t,MV[n]['length']))); q={k:p for k,p in q.items() if isinstance(p,(list,tuple))}
    if mir:
        sw=lambda k:k[:-1]+{'L':'R','R':'L'}[k[-1]] if k[:-1] in('sh','el','ha','hp','kn','ft') else k
        q={sw(k):[-p[0],p[1],p[2]] for k,p in q.items()}
    return q
def joints(c):
    q={k:STAND[k] for k in KEY}
    for v,t,w,m in((c.get('hv'),c.get('ht'),c.get('hw',0),c.get('hir')),(c.get('mv'),c.get('mt'),c.get('mw',0),c.get('mir'))):
        if v and w>.02: b=mvq(v,round(t,2),m); q={k:[q[k][i]+(b[k][i]-q[k][i])*w for i in range(3)] for k in KEY}
    x,y=c['x'],c['y']; X=math.hypot(*x[:2]) or 1
    return {k:[c['o'][i]+x[i]*p[1]-y[i]*p[0]+(p[2]*X if i==2 else 0) for i in range(3)] for k,p in q.items()}
def inside(p,v,box,grow=0):
    y=math.radians(v['yaw']); dx,dy=p[0]-v['o'][0],p[1]-v['o'][1]; lx=dx*math.cos(y)+dy*math.sin(y); ly=-dx*math.sin(y)+dy*math.cos(y)
    return any(a-grow<lx<b+grow and abs(ly)<w+grow and p[2]-v['o'][2]<h+grow for a,b,w,l,h in box) and (lx,ly)
SC=json.load(open('/home/claude/whiteout-road/data/scenes.json'))['scenes']
PARK=[dict(k='veh',vis=1,o=[v['at'][0],90000+v['at'][1],0],yaw=v['yaw'],park=1) for v in SC['town_street']['vehicles']]
def near(v,f): return not v.get('park') and abs(v['o'][0]-f['car'][0])<.2 and abs(v['o'][1]-f['car'][1])<.2 # positions are printed with two decimals, the car with one
def one(a):
    e,c,t,camp,car,party=a; out=[]; env=dict(os.environ,CAMP=camp,PARTY=party,NOPUFF='1')
    r=subprocess.run(['./moprev','n_'+e,c,str(t),'check','real',car],capture_output=True,text=True,env=env)
    fr=[json.loads(l) for l in r.stdout.split('\n') if l[:1]=='{']
    if r.returncode or not fr: return a,['CRASH'],0
    seen=set(); incar=e in('buried','keys','exhaust') or c=='drive'
    def say(k,m):
        if k not in seen: seen.add(k); out.append(m)
    pj={}; pf=None; start=0; first={}; ch=None
    for n,f in enumerate(fr):
        P,L=f['p'],f['l']; T=f['t']; d=[L[i]-P[i] for i in range(3)]; q=math.sqrt(sum(v*v for v in d)); F=[v/q for v in d]; rn=math.hypot(F[0],F[1]) or 1; R=[-F[1]/rn,F[0]/rn,0]; U=[F[1]*R[2]-F[2]*R[1],F[2]*R[0]-F[0]*R[2],F[0]*R[1]-F[1]*R[0]]
        if U[2]<0: U=[-v for v in U]
        k=1/math.tan(math.radians(f['fov']/2))
        def scr(p):
            v=[p[i]-P[i] for i in range(3)]; z=sum(v[i]*F[i] for i in range(3))
            return None if z<8 else (k*sum(v[i]*R[i] for i in range(3))/z, ASP*k*sum(v[i]*U[i] for i in range(3))/z, z)
        held=f['shot']==-1 or n==len(fr)-1
        cut=not pf or pf['shot']!=f['shot']
        if cut: start=n; first={}
        dark=f['fade']>.97
        J={}; veh=[x for x in f['c'] if x['k']=='veh' and x['vis']]+(PARK if camp=='town_street' and e not in('above','chimney','chair','buried','keys','exhaust') else [])
        for x in f['c']:
            if x['k']!='person' or not x['vis'] or 'mv' not in x and x['o'][0]==0: continue
            if 'mv' not in x: continue
            J[x['id']]=(x,joints(x))
        for i,(x,j) in J.items():
            s=scr(j['head']); s2=scr(j['hips']); vis=(s and abs(s[0])<1.05 and abs(s[1])<1.1) or (s2 and abs(s2[0])<1.05 and abs(s2[1])<1.1)
            if n==start: first[i]=(j,vis)
            if n==start+2 and i in first and (first[i][1] or vis) and not dark:
                dz=math.dist(first[i][0]['head'],j['head'])
                if dz>30: say(('pop',i,f['shot']),f'{T:.2f}s POP {x["who"]} head moved {dz:.0f} cm in the first 2 frames, shot {f["shot"]}')
            if not cut and i in pj and vis and not dark:
                b=pj[i]; dh=math.dist(b[1]['hips'],j['hips']); dd=math.dist(b[1]['head'],j['head'])
                if max(dh,dd)>21: say(('jump',i,f['shot']),f'{T:.2f}s JUMP {x["who"]} {max(dh,dd):.0f} cm in a frame, shot {f["shot"]}')
                mv=math.dist(b[0]['o'],x['o'])*24
                if mv>25 and j['hips'][2]-x['o'][2]<72: say(('slide',i,f['shot']),f'{T:.2f}s SLIDE {x["who"]} {mv:.0f} cm/s, hips {j["hips"][2]-x["o"][2]:.0f}, shot {f["shot"]}')
                if abs(b[0]['o'][2]-x['o'][2])>25: say(('z',i),f'{T:.2f}s HEIGHT {x["who"]}')
            if vis and not dark:
                for v in veh:
                    if near(v,f) and x['o'][2]-v['o'][2]>12: continue # sits in it
                    bx=BOX[car] if near(v,f) else BOX['pickup' if e=='midwife' and not v.get('park') else 'minivan']
                    for kk,p in j.items():
                        h=inside(p,v,bx)
                        if h: say(('veh',i,f['shot']),f'{T:.2f}s IN {"PARKED " if v.get("park") else ""}VEHICLE {x["who"]} {kk} at {h[0]:.0f},{h[1]:.0f}, shot {f["shot"]}'); break
            if s:
                for kk in('head','hips'):
                    g=math.dist(j[kk],P)
                    if g<(38 if kk=='head' else 45) and not dark: say(('near',i,f['shot']),f'{T:.2f}s CAMERA {g:.0f} cm from {x["who"]} {kk}, shot {f["shot"]}')
            if held and s and s2 and abs(s[0])<.95 and s[2]<1500:
                top=s[1]+ASP*k*13/s[2]
                if top>1.02 and s2[1]<1 : say(('cut',i),f'{T:.2f}s HEAD CUT {x["who"]} top at {top:.2f} (x {s[0]:.2f}, {s[2]:.0f} cm)')
        ids=list(J)
        if not dark:
          for a_ in range(len(ids)):
            for b_ in range(a_+1,len(ids)):
                A,B=J[ids[a_]],J[ids[b_]]; g=math.dist(A[1]['hips'],B[1]['hips'])
                if g<26 and not incar: say(('hip',a_,b_),f'{T:.2f}s OVERLAP {A[0]["who"]}/{B[0]["who"]} hips {g:.0f} cm, shot {f["shot"]}')
        if True:
            for v in veh:
                own=near(v,f)
                if e in('buried','keys','exhaust') and own: continue
                if inside(P,v,BOX[car] if own else BOX['pickup' if e=='midwife' and not v.get('park') else 'minivan'],25): say(('cam',f['shot']),f'{T:.2f}s CAMERA IN VEHICLE, shot {f["shot"]}')
        if n%3==0:
            for a_ in range(len(veh)):
                for b_ in range(len(veh)):
                    A,B=veh[a_],veh[b_]
                    if a_==b_ or A.get('park') : continue
                    own=near(A,f); bx=BOX[car] if own else BOX['pickup']; y=math.radians(A['yaw'])
                    ob=BOX[car] if near(B,f) else BOX['minivan' if B.get('park') else 'pickup']
                    x0,x1=min(q[0] for q in bx),max(q[1] for q in bx)
                    for lx in range(int(x0),int(x1)+1,40):
                        for ly in(-98,0,98):
                            if inside((A['o'][0]+lx*math.cos(y)-ly*math.sin(y),A['o'][1]+lx*math.sin(y)+ly*math.cos(y),40),B,ob): say(('vv',),f'{T:.2f}s VEHICLES TOUCH')
        # the car itself: how fast it turns against how fast it goes
        if pf and f['carv'] and pf['carv']:
            w=abs((f['car'][2]-pf['car'][2]+180)%360-180)*24; sp=math.dist(f['car'][:2],pf['car'][:2])*24
            if w>42 and not held and not cut: say(('spin',),f'{T:.2f}s CAR turns {w:.0f} deg/s at {sp:.0f} cm/s')
        pj=J; pf=f
    return a,out,len(fr)
if __name__=='__main__':
    cars=sys.argv[1].split(','); camps=sys.argv[2].split(','); want=sys.argv[3:]
    parties=os.environ.get('PARTIES','walt;walt,mara,dale;,;walt,mara,dale,irene,toby').split(';')
    L=[]
    for l in subprocess.run(['python3','/tmp/rl/all.py'],capture_output=True,text=True).stdout.split():
        e,c,t=l.split(':')
        n0={'tooth':1,'awake':1,'birthday':1,'who':2,'keys':2}.get(e,0)
        if want and not any(l==w or l.startswith(w+':') for w in want): continue
        room=e in('above','chimney','chair'); own=e in('buried','keys','exhaust')
        for car in cars:
            if room and car!=cars[0]: continue
            for camp in (camps if not(room or own) else camps[:1]):
                for p in [q for q in parties if len([z for z in q.split(',') if z])>=n0]: L.append((e,c,int(t),camp,car,p))
    tot=0; bad=0
    with ProcessPoolExecutor(4) as X:
        for a,o,n in X.map(one,L,chunksize=2):
            tot+=1
            if o: bad+=1; print(*a[:5],'n=%d'%len([q for q in a[5].split(',') if q])); [print('   ',x) for x in o[:12]]
    print('runs',tot,'with findings',bad)
