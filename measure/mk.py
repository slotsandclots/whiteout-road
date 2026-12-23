import sys;src=open('/tmp/pick.py').read().split("for v,*ks in P:")[0];exec(src)
import os,shutil
v=sys.argv[1];ks=dict((p[0],p[1:]) for p in P)[v];O='/tmp/toby_in/';shutil.rmtree(O,ignore_errors=True);os.makedirs(O)
for l,k in zip(L,ks):
    s,sr=sf.read(f'{S}talk_toby_{l}__toby_{v}_{k}.wav');s=edge(s,sr,.06,.15);sf.write(O+'talk_toby_'+l+'.wav',s,sr,subtype='PCM_16');print(l,round(len(s)/sr,2))
os.makedirs('/tmp/clean',exist_ok=True);shutil.rmtree('/tmp/clean/vo',ignore_errors=True);os.makedirs('/tmp/clean/vo');shutil.copy(O+'talk_toby_like_this.wav','/tmp/clean/vo/toby_f6ada9bc.wav')
