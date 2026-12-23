import sys,json,glob,os,re,subprocess,numpy as np
from pocketsphinx import Decoder
B='/tmp/vt/'
P={j['id']:j['text'] for j in json.load(open(B+'wreck-lines.json'))['jobs']};d=Decoder(samprate=16000,loglevel='FATAL')
W=lambda t:re.findall(r"[a-z']+",t.lower())
fs=sorted(glob.glob(B+'wreck/spoken/*.wav'))
for f in fs[int(sys.argv[1])::4]:
    i,n=os.path.basename(f)[:-4].rsplit('_',1);t=P[i]
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    d.start_utt();d.process_raw(raw,full_utt=True);d.end_utt();h=d.hyp();h=h.hypstr if h else ''
    w=W(t);hh=W(h);print(i,n,f"{len(raw)/32000:.1f}",f"{sum(x in hh for x in w)}/{len(w)}",h[:60],sep='\t',flush=True)
