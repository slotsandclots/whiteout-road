import soundfile as sf,numpy as np,subprocess,os,json,csv,sys
S='/tmp/vt/wreck/spoken/';T='/tmp/clean/';os.makedirs(T,exist_ok=True)
R={'talk_dale_glass_out':3,'talk_dale_nobody_wave':1,'talk_dale_too_fast':2,'talk_dale_what':2,'talk_dale_wheel':3,'talk_irene_driver':3,'talk_irene_forty_years':2,'talk_irene_turn_on':1,'talk_mara_breathing':1,'talk_mara_count':1,'talk_mara_feel_hands':3,'talk_mara_forty_one':3,'talk_mara_heads_down':1,'talk_mara_unclip':2,'talk_toby_didnt_touch':2,'talk_toby_hello':2,'talk_toby_like_this':1,'talk_toby_take_hand':3,'talk_vivian_case':3,'talk_vivian_lights':2,'talk_walt_hold_on':3,'talk_walt_road':2,'wreck_1':2,'wreck_2':1,'wreck_3':1,'wreck_4':2,'wreck_5':2}
MAX={'talk_dale_what':1.55,'talk_vivian_case':2.35,'wreck_3':4.5,'talk_mara_count':3.7,'talk_mara_forty_one':1.95}
PAUSE={'talk_vivian_case':.18,'wreck_3':.22,'talk_irene_forty_years':.35,'talk_mara_heads_down':.2,'talk_mara_count':.8,'talk_toby_hello':.7}
def trim(s,sr,keep=None):
    N=sr//100;r=np.array([np.sqrt(np.mean(s[i:i+N]**2)) for i in range(0,len(s)-N+1,N)]);on=r>max(np.percentile(r,95)*.03,.002)
    w=np.where(on)[0];a,b=max(0,w[0]-4),min(len(r),w[-1]+9);out=[];k=a
    lim=int((keep or 9)*100)
    while k<b:
        if on[k]: out.append(s[k*N:(k+1)*N]);k+=1;continue
        e=k
        while e<b and not on[e]: e+=1
        g=s[k*N:e*N]
        if e-k>lim: h=lim*N//2;f=np.linspace(1,0,240);x=g[:h].copy();y=g[-h:].copy();x[-240:]*=f;y[:240]*=f[::-1];g=np.concatenate([x,y])
        out.append(g);k=e
    return np.concatenate(out)
def make(src,name,keep=None,mx=None):
    s,sr=sf.read(src);s=trim(s,sr,keep);d=len(s)/sr;t=1
    if mx and d>mx:
        t=d/mx;sf.write('/tmp/x.wav',s,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/x.wav','-af',f'atempo={t:.4f}','-ar',str(sr),'-c:a','pcm_s16le','/tmp/y.wav'],check=True);s,sr=sf.read('/tmp/y.wav')
    sf.write(T+name+'.wav',s,sr,subtype='PCM_16');return len(s)/sr,t
for n,k in R.items():
    f=f"{S}{n}{'__toby_4' if n.startswith('talk_toby') else ''}_{k}.wav";d,t=make(f,n,PAUSE.get(n,.6),MAX.get(n));print(n,round(d,2),f'speed x{t:.2f}' if t>1 else '')
P={r['id']:r['take'] for r in csv.DictReader(open('/tmp/vt/wreck/report.csv')) if r['chosen'] and not r['id'].startswith(('talk','wreck'))};P['dale_900fc6c5']=1
os.makedirs(T+'vo',exist_ok=True)
for i,k in P.items(): make(f'{S}{i}_{k}.wav','vo/'+i,.8)
r=lambda n:sf.read(T+n+'.wav')[0]
for i,ns in {'toby_f6ada9bc':['talk_toby_like_this'],'irene_c68fb52f':['talk_irene_forty_years'],'dale_d65a2c3c':['talk_dale_too_fast'],'walt_629fb2e6':['talk_walt_hold_on'],'mara_676ae250':['talk_mara_feel_hands','talk_mara_unclip']}.items():
    x=r(ns[0]);
    if len(ns)>1:x=np.concatenate([x,np.zeros(12000),r(ns[1])])
    sf.write(T+'vo/'+i+'.wav',x,24000,subtype='PCM_16')
print(len(os.listdir(T+'vo')))
