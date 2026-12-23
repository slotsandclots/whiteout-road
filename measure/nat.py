import soundfile as sf,numpy as np,glob,os
def m(f):
    s,sr=sf.read(f);N=sr//100;r=np.array([np.sqrt(np.mean(s[i:i+N]**2)) for i in range(0,len(s)-N+1,N)]);db=20*np.log10(r+1e-7);top=np.percentile(db,95)
    sp=db>top-30;w=np.where(sp)[0];mid=db[w[0]:w[-1]+1]
    q=mid<top-30;runs=[];c=0
    for x in q:
        if x:c+=1
        else:
            if c>=15:runs.append(c*.01)
            c=0
    floor=np.percentile(mid[q],50)-top if q.any() else 0
    breath=((mid<top-30)&(mid>top-50)).sum()*.01
    S=np.abs(np.fft.rfft(s))**2;fr=np.fft.rfftfreq(len(s),1/sr);c=np.cumsum(S[::-1])[::-1]/S.sum();roll=fr[np.where(c>1e-5)[0][-1]]
    return len(runs),np.mean(runs) if runs else 0,floor,breath,mid[q].size*.01,roll,(len(s)/sr-w[-1]*.01)
for d in ('picks','picks-energy','picks-soft','../current-tool'):
    A=np.array([m(f) for f in glob.glob(d+'/*.wav')]);print(d.ljust(16),'pauses/line %.1f  len %.2f  floor %.0f dB  breath-level %.2fs of quiet %.2fs  top %.0f Hz  tail %.2fs'%tuple(A.mean(0)))
