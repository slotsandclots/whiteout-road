import subprocess,os,sys,collections
from concurrent.futures import ThreadPoolExecutor
def run(s): return subprocess.run(['./prev','b.txt','o','24','0','60','0',str(s)],env={**os.environ,'ACT':'1'},capture_output=True,text=True).stdout
off=[];road=[];hc=0;cross=collections.Counter();n=0;still=collections.defaultdict(list)
mid={'toby':(0+0,21+0),'irene':(-21,21)}
for out in ThreadPoolExecutor(4).map(run,range(100,4200,205)):
    D=collections.defaultdict(list)
    for l in out.splitlines():
        if l.startswith('M '):
            _,t,w,a,g,l_,r_=l.split(); D[w].append((float(t),float(a),float(g),float(l_),float(r_)))
    for w,v in D.items():
        hc=max(hc,max(abs(x[1]) for x in v))
        for x in v:
            n+=1
            if w=='irene' and max(abs(x[3]),abs(x[4]))>22: cross[w]+=1
            if w=='toby' and min(x[3],x[4])<20: cross[w]+=1
            if w=='mara' and max(x[3],x[4])>-20: cross[w]+=1
        # longest time without 3 degrees of change of look
        s=v[0];L=0
        for x in v:
            if abs(x[2]-s[2])>3: L=max(L,x[0]-s[0]); s=x
        still[w].append(L)
    v=D['player'];st=None;o=abs(v[0][2])>12;t0=0
    for x in v:
        q=abs(x[2])>12
        if q!=o: (off if o else road).append(x[0]-t0);t0=x[0];o=q
print('driver looks away: longest %.2f s, mean %.2f; road in between: shortest %.2f'%(max(off),sum(off)/len(off),min(road)))
print('head against chest at most %.0f'%hc,'hands over the line between seats',dict(cross),'of',n)
print('longest hold of one look, mean over runs',{k:round(sum(v)/len(v),1) for k,v in still.items()})
