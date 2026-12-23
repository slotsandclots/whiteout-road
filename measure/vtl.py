# apparent vocal tract length from formant peaks (LPC), median over voiced frames
import soundfile as sf,numpy as np,sys,glob,os
def vtl(f):
    s,sr=sf.read(f);s=s[::1]
    n=int(len(s)*11000/sr);S=np.fft.rfft(s);k=n//2+1;S=S[:k];s=np.fft.irfft(S,n);sr=11000
    s=np.append(s[0],s[1:]-.97*s[:-1]);N=330;P=12;F=[];f0=[]
    e=np.array([np.mean(s[i:i+N]**2) for i in range(0,len(s)-N,N//2)]);th=np.percentile(e,95)*.05
    for q,i in enumerate(range(0,len(s)-N,N//2)):
        if e[q]<th: continue
        w=s[i:i+N]*np.hamming(N);r=np.correlate(w,w,'full')[N-1:N+P]
        R=np.array([[r[abs(a-b)] for a in range(P)] for b in range(P)])+np.eye(P)*r[0]*1e-6
        a=np.linalg.solve(R,r[1:P+1]);z=np.roots(np.r_[1,-a]);z=z[z.imag>0];fr=np.angle(z)*sr/2/np.pi;bw=-np.log(abs(z))*sr/np.pi
        fr=np.sort(fr[(fr>200)&(bw<500)])
        if len(fr)>=4: F.append(fr[:4])
    F=np.median(np.array(F),0);x=np.array([1,3,5,7]);d=(F*x).sum()/(x*x).sum()
    return 35000/(4*d),F.round()
for f in sys.argv[1:]: v,F=vtl(f);print(os.path.basename(f).ljust(26),f"{v:.1f} cm",F)
