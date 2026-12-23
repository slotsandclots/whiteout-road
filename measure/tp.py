import sys,glob,os,csv,collections,numpy as np,soundfile as sf
sys.argv=['x'];exec(open('/tmp/vtl.py').read())
def f0(f):
    s,sr=sf.read(f);N=1200;o=[]
    e=[np.mean(s[i:i+N]**2) for i in range(0,len(s)-N,480)];th=np.percentile(e,95)*.05
    for q,i in enumerate(range(0,len(s)-N,480)):
        if e[q]<th: continue
        w=(s[i:i+N]-s[i:i+N].mean())*np.hanning(N);r=np.fft.irfft(abs(np.fft.rfft(w,4096))**2);r/=r[0]
        k=np.arange(55,370);c=r[k]/(1-k/N)
        m=c.max()
        if m>.5:
            z=[x for x in k[1:-1] if r[x]>r[x-1] and r[x]>=r[x+1] and r[x]/(1-x/N)>.85*m]
            if z:o.append(sr/z[0])
    return np.percentile(o,[10,50,90]) if o else np.zeros(3)
rep={(r['id'],r['take']):r for r in csv.DictReader(open('/tmp/vt/toby/report.csv'))}
R=collections.defaultdict(list)
for f in sorted(glob.glob('/tmp/vt/toby/spoken/*.wav')):
    b=os.path.basename(f)[:-4];i,t=b.rsplit('_',1);l,w=i.split('__');p=f0(f);v=vtl(f)[0]
    try:pa=f0(f.replace('spoken','acted'))[1]
    except: pa=0
    r=rep[i,t];d=sf.info(f).duration
    R[w].append((l[10:],t,p.round(),round(v,1),round(pa),r['own_voice'],r['good'],round(d,2)))
for w,x in R.items():
    print(w,'median f0',round(np.median([a[2][1] for a in x])),'vtl',round(np.median([a[3] for a in x]),1))
    for a in x: print('   ',*a)
for n in ['toby','toby_first']: f=f'/tmp/vt/refs/{n}.wav';print(n,f0(f).round(),vtl(f)[0])
