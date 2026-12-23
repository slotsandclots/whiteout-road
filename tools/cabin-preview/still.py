# head turn + tilt + nod of listeners: the longest time in which the head stays within 2.5 degrees, while somebody speaks
import subprocess,os
from concurrent.futures import ThreadPoolExecutor
import collections
R=lambda s:subprocess.run(['./prev','b.txt','o','24','0','22','0',str(s)],env={**os.environ,'ACT':'1'},capture_output=True,text=True).stdout
W=collections.defaultdict(list);G=collections.defaultdict(list)
for out in ThreadPoolExecutor(4).map(R,range(50,3000,150)):
    D=collections.defaultdict(list);E=collections.defaultdict(list)
    for l in out.splitlines():
        if ' yaw ' in l:
            f=l.split();D[f[1]].append((float(f[0]),float(f[3]),float(f[7]),float(f[3])+float(f[5])))
    for w,v in D.items():
        for S,ks in((W,(1,2)),(G,(3,))):
            L=0;st=0
            for i in range(len(v)):
                while any(max(x[k] for x in v[st:i+1])-min(x[k] for x in v[st:i+1])>3 for k in ks): st+=1
                L=max(L,v[i][0]-v[st][0])
            S[w].append(L)
print('head still, worst/mean',{k:(round(max(v),1),round(sum(v)/len(v),1)) for k,v in W.items()});print('gaze still',{k:(round(max(v),1),round(sum(v)/len(v),1)) for k,v in G.items()})
