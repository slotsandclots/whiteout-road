import soundfile as sf,numpy as np
P=[('b1',2,2,2,1),('a1',1,2,1,1),('c2',1,1,1,2),('d2',1,1,2,1),('m5',2,1,1,1)]
L=['like_this','take_hand','didnt_touch','hello'];S='/tmp/vt/toby/spoken/';out=[];t=0
def edge(s,sr,a=.1,b=.25):
    N=sr//100;r=np.array([np.sqrt(np.mean(s[i:i+N]**2)) for i in range(0,len(s)-N+1,N)]);w=np.where(r>max(np.percentile(r,95)*.03,.002))[0]
    i=max(0,int(w[0]*N-a*sr));j=min(len(s),int(w[-1]*N+b*sr));return s[i:j]
for v,*ks in P:
    print(v,round(t,1),end=' ')
    for l,k in zip(L[:3],ks):
        f=f'{S}talk_toby_{l}__toby_{v}_{k}.wav';s,sr=sf.read(f);s=edge(s,sr);g=np.zeros(int(sr*(.45 if l!='didnt_touch' else 1.6)))
        out+=[s,g];t+=(len(s)+len(g))/sr;print(l,k,round(len(s)/sr,2),end=' ')
    print()
sf.write('/tmp/five.wav',np.concatenate(out),sr)
import glob
for v,*ks in P:
    for l,k in zip(L,ks):
        import sys
try:
    from pocketsphinx import Decoder,Config
    d=Decoder(samprate=16000)
    for v,*ks in P:
        for l,k in zip(L,ks):
            s,sr=sf.read(f'{S}talk_toby_{l}__toby_{v}_{k}.wav');n=int(len(s)*16000/sr);X=np.fft.rfft(s)[:n//2+1];x=np.fft.irfft(X,n)*n/len(s)
            d.start_utt();d.process_raw((np.clip(x,-1,1)*32767).astype('<i2').tobytes(),full_utt=True);d.end_utt();h=d.hyp();print(v,l,k,'|',h.hypstr if h else None)
except Exception as e: print(e)
