import os,json,subprocess,math,re
from concurrent.futures import ThreadPoolExecutor as T
L=json.load(open('/home/claude/whiteout-road/tools/check/scene_lengths.json'))
def one(k):
    a=k.split('/'); a=a if len(a)>1 else [a[0],'-','0']
    E=dict(os.environ)
    if k[:2]=='g_' and a[1] in('take','squeeze','relieve') or k in('g_joss/truth/0','g_joss/truth/1'): E['PARTY']='walt,mara,dale,'+a[0][2:]
    r=subprocess.run(['./moprev',*a,'n2','real'],cwd='/tmp/mp',capture_output=True,text=True,env=E)
    if k.startswith('n_') and 'CUTS' not in r.stderr: r=subprocess.run(['./moprev',*a,'n2','real'],cwd='/tmp/mp',capture_output=True,text=True,env=dict(os.environ,CAMP='night_car' if a[0] in('n_buried','n_keys','n_exhaust') else 'back_room'))
    if a[1]!='-':
        pass
    m=re.findall(r'length ([\d.]+) cams.*\nCUTS(.*)\nFADES(.*)',r.stderr)
    if not m: return k,None
    ln,c,f=m[-1]; fr=[]
    for l in r.stdout.splitlines():
        d=json.loads(l)
        if d['shot']<0: continue
        p,q=d['p'],d['l'];yaw=math.atan2(q[1]-p[1],q[0]-p[0]);see=[]
        for x in d['c']:
            if x['k']!='person' or not x.get('vis'): continue
            o=x['o'];dx,dy=o[0]-p[0],o[1]-p[1];a=(math.degrees(math.atan2(dy,dx)-yaw)+180)%360-180;D=math.hypot(dx,dy)
            if abs(a)<d['fov']*.55 and D<2500: see.append([x['who'],round(D/100,1),round(a/d['fov']*2,1)])
        fr.append([d['t'],d['shot'],sorted(see,key=lambda s:s[1])])
    return k,dict(len=float(ln),cuts=[float(x) for x in c.split()],fades=[[float(y) for y in x.split(':')] for x in f.split()],see=fr)
with T(4) as ex: R=dict(ex.map(one,L))
json.dump(R,open('/tmp/dump.json','w'))
bad=[k for k in R if not R[k]]; print('none',bad)
for k,v in R.items():
    if v and abs(v['len']-L[k][0])>.3: print(k,L[k][0],v['len'])
