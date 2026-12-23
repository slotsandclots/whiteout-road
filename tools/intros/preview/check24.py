# every frame at 24 fps: people who appear, vanish or jump, props switched, and cameras that jump inside a shot
import sys,json,subprocess,math
x=sys.argv[1]; L=float(sys.argv[2]); n=int(L*24)
p=subprocess.Popen(['./prev',x,','.join('%.4f'%(i/24+.001) for i in range(n))],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
last=None; out={}
def note(k,t): out.setdefault(k,[]).append(t)
for l in p.stdout:
    if l[0]!='{': continue
    f=json.loads(l); P=[(c['who'],c['o'],c.get('mv',''),c.get('mw',0),c.get('hw',0),c.get('mt',0),c.get('hv','')) for c in f['c'] if c['k']=='person']; N=sum(c['k'] not in('person','spot','point') for c in f['c'])
    if last and last[0]==f['shot'] and f['fade']<.98:
        if [a[0] for a in P]!=[a[0] for a in last[1]]: note('people switched cam %d'%f['shot'],f['t'])
        else:
            for a,b in zip(P,last[1]):
                d=math.dist(a[1],b[1])
                rel=math.dist([a[1][i]-f['p'][i] for i in range(3)],[b[1][i]-last[3][i] for i in range(3)])
                if min(d,rel)>16: note('%s jumps cam %d'%(a[0],f['shot']),f['t'])
                if a[2]!=b[2] and a[2] and b[2] and not a[6]: note('%s cut %s>%s cam %d'%(a[0],b[2],a[2],f['shot']),f['t'])
        if N!=last[2]: note('props switched cam %d'%f['shot'],(f['t'],N-last[2]))
        d=math.dist(f['p'],last[3])
        if d>60: note('camera moves %d cm a frame cam %d'%(round(d,-1),f['shot']),f['t'])
    last=(f['shot'],P,N,f['p'])
for k,v in out.items(): print(k,len(v),v[:4],v[-1])
print(x,n,'frames done')
