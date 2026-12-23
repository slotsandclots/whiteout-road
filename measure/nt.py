import sys,glob,os,csv,json,re,numpy as np,soundfile as sf
src=open('/tmp/tp.py').read().split("rep={")[0];exec(src)
from pocketsphinx import Decoder
d=Decoder(samprate=16000,loglevel='FATAL')
D=sys.argv[0]
def st(f):
    s,sr=sf.read(f);N=sr//100;r=np.array([np.sqrt(np.mean(s[i:i+N]**2)) for i in range(0,len(s)-N+1,N)]);db=20*np.log10(r/np.percentile(r,95)+1e-9)
    sp=np.where(db>-26)[0];br=((db>-50)&(db<=-26)).sum()/100;q=(db<=-32)[sp[0]:sp[-1]].sum()/100
    n=int(len(s)*16000/sr);X=np.fft.rfft(s)[:n//2+1];x=np.fft.irfft(X,n)*n/len(s)
    d.start_utt();d.process_raw((np.clip(x,-1,1)*32767).astype('<i2').tobytes(),full_utt=True);d.end_utt();h=d.hyp()
    return round(len(s)/sr,2),round(br,2),round(q,2),f0(f).round(),(h.hypstr if h else '')
R=os.path.abspath(os.environ['DIR']);rep={(r['id'],r['take']):r for r in csv.DictReader(open(R+'/report.csv'))}
for f in sorted(glob.glob(R+'/acted/*.wav')):
    i,t=os.path.basename(f)[:-4].rsplit('_',1);r=rep[i,t];a=st(f);print(i,t,r['own_voice'],r['closest_other'],*a[:3],a[3],a[4])
