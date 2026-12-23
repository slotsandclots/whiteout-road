import json,subprocess,os,re
from concurrent.futures import ThreadPoolExecutor
R='/home/claude/whiteout-road/'
ev={e['id']:e for f in('events','events_more') for e in json.load(open(R+'data/%s.json'%f))}
H=dict(thank='paramedicHelped',together='townHelped',leap='flareHelped',own='hostWronged',force='hostWronged',stay_with='flareWronged',jam='womanWronged')
J=[]
for id in('x_narrows','x_narrows_hold'):
    J.append((id,'-',0,'hostWronged' if id.endswith('hold') else 'paramedicHelped'))
    for c in ev[id]['choices']:
        for i in range(len(c['outcomes'])): J.append((id,c['id'],i,H.get(c['id'],'hostWronged' if id.endswith('hold') else '')))
def go(j):
    out=[]
    for car in('minivan','snowplow'):
        r=subprocess.run(['./moprev',j[0],j[1],str(j[2]),'n1','real',car],capture_output=True,text=True,env=dict(os.environ,CUTS='1',MARK=j[3],PARTY='walt,mara,dale',ACTOR='dale'))
        m=re.search(r'CUTS (\S+) (\[.*\])',r.stdout); out.append((float(m[1]),json.loads(m[2])) if m else None)
    return out
with ThreadPoolExecutor(4) as X: res=list(X.map(go,J))
p=R+'tools/check/scene_lengths.json'; L=json.load(open(p))
for j,(a,b) in zip(J,res):
    k=j[0] if j[1]=='-' else '%s/%s/%d'%j[:3]
    if not a: print('NONE',k); continue
    L[k]=[round(a[0],2),0,None,a[1]]
    if b and len(b[1])!=len(a[1]): print('cuts differ',k,len(a[1]),len(b[1]))
open(p,'w').write('{\n'+',\n'.join('"%s": %s'%(k,json.dumps(L[k],separators=(',',':'))) for k in sorted(L))+'\n}\n')
