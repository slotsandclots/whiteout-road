import sys,json,math,subprocess,os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); sys.path.insert(0,ROOT+'/tools/anim'); sys.dont_write_bytecode=True
import check_game_moves as G
from PIL import Image,ImageDraw
op,times,out=sys.argv[1:4]; W=int(sys.argv[4]) if len(sys.argv)>4 else 640; cols=int(sys.argv[5]) if len(sys.argv)>5 else 2; low=sys.argv[6:7]; H=int(W/2.39)
D=ROOT+'/data/'
MV=json.load(open(D+'moves_%s.json'%op)); I=json.load(open(D+'intro_%s.json'%op))
WP=json.load(open(D+'wreck_people.json'))['people']
def topcol(who):
    p=I['people'].get(who) or {}
    if p.get('tint',{}).get('Top'): return p['tint']['Top'],p['tint'].get('Bottom',[.04,.04,.05])
    base={'dale':(.55,.17,.02),'toby':(.05,.3,.15),'vivian':(.3,.3,.27),'mara':(.1,.3,.35),'irene':(.2,.12,.18)}
    return base.get(who,(.12,.12,.14)),(.04,.04,.05)
r=subprocess.run(['./prev',op,times]+low,capture_output=True,text=True); sys.stderr.write(r.stderr[-1800:])
fr=[json.loads(l) for l in r.stdout.split('\n') if l[:1]=='{']; ims=[]
for l in r.stdout.split('\n'):
    if l[:4]=='#sub' : print(l)
KN=dict(box=0,sphere=1,cylinder=2,cone=1)
for F in fr:
    o=['C %f %f %f %f %f %f %f %f'%(*F['p'],*F['l'],F['fov'],F['roll'])]; lab=[]
    def P(k,c,x,y,z,col,em=0): o.append('P %d '%k+' '.join('%.3f'%v for v in (*c,*x,*y,*z,*col))+' %d'%em)
    oz=I['origin'][2]
    P(0,(F['p'][0],F['p'][1],-2),(20000,0,0),(0,20000,0),(0,0,1.5),(.75,.8,.9))
    def ball(c,rad,col): P(1,c,(rad,0,0),(0,rad,0),(0,0,rad),col)
    def bone(a,b,rad,col):
        d=[b[i]-a[i] for i in range(3)]; l=math.sqrt(sum(v*v for v in d))
        if l<.1: return
        d=[v/l for v in d]; s=[d[1]*.1-d[2]*.9,d[2]*.3-d[0]*.1,d[0]*.9-d[1]*.3]; n=math.sqrt(sum(v*v for v in s)); s=[v/n for v in s]; t=[d[1]*s[2]-d[2]*s[1],d[2]*s[0]-d[0]*s[2],d[0]*s[1]-d[1]*s[0]]
        P(2,[(a[i]+b[i])/2 for i in range(3)],[v*rad for v in s],[v*rad for v in t],[v*l/2 for v in d],col); ball(a,rad,col); ball(b,rad,col)
    for c in F['c']:
        k=c['k']
        if k in('spot','point'): o.append('L %d '%(k=='spot')+' '.join('%.3f'%v for v in (*c['o'],*c['d'],c['cd'],c['rad'],c['cone'],*c['col']))+' %d'%c['sh']); continue
        if k=='puff':
            o.append('F '+' '.join('%.3f'%v for v in (*c['o'],2*math.dist((0,0,0),c['x']),2*math.dist((0,0,0),c['y']),*c['col'],c['op']))); continue
        if k!='person': P(KN[k],c['o'],c['x'],c['y'],c['z'],c['col'],c['em']); continue
        x,y=c['x'],c['y']; X=math.hypot(*x[:2]) or 1; col,leg=topcol(c['who']); skin=(.5,.35,.27)
        W2=lambda p:[c['o'][i]+x[i]*p[1]-y[i]*p[0]+(p[2]*X if i==2 else 0) for i in range(3)]
        if c['sit']: q=dict(hips=[0,0,94],neck=[0,-8,150],head=[0,-4,165],nose=[0,8,165],shL=[18,-8,146],shR=[-18,-8,146],elL=[22,5,118],elR=[-22,5,118],haL=[10,30,108],haR=[-10,30,108],hpL=[9,0,92],hpR=[-9,0,92],knL=[12,42,98],knR=[-12,42,98],ftL=[12,48,58],ftR=[-12,48,58])
        else:
            s=30*math.sin(c.get('wt',0)*2*math.pi)*c.get('ww',0)
            q=dict(hips=[0,0,94],neck=[0,2,148],head=[0,5,163],nose=[0,17,163],shL=[18,2,143],shR=[-18,2,143],elL=[24,-2-s*.4,116],elR=[-24,-2+s*.4,116],haL=[23,8-s*.7,92],haR=[-23,8+s*.7,92],hpL=[9,0,91],hpR=[-9,0,91],knL=[10,4+s*.5,50],knR=[-10,4-s*.5,50],ftL=[11,s,9],ftR=[-11,-s,9])
        def mvq(n,t,mir):
            q=G.pose(MV[n]['tracks'],max(0,min(t,MV[n]['length'])))
            if mir:
                sw=lambda k:k[:-1]+{'L':'R','R':'L'}[k[-1]] if k[:-1] in('sh','el','ha','hp','kn','ft') else k
                q={sw(k):([-p[0],p[1],p[2]] if isinstance(p,list) else p) for k,p in q.items()}
            return q
        def mix(a,b,w): return {k:[a[k][i]+(b[k][i]-a[k][i])*w for i in range(3)] if isinstance(b[k],(list,tuple)) else b[k] for k in b if k in a}
        if c.get('hv') and c['hw']>.02: q=mix(q,mvq(c['hv'],c['ht'],c['hir']),c['hw'])
        if c.get('mv') and c['mw']>.02: q=mix(q,mvq(c['mv'],c['mt'],c['mir']),c['mw'])
        q={k:W2(p) for k,p in q.items() if isinstance(p,(list,tuple))}
        bone(q['hips'],q['neck'],15,col)
        for a,b,rd,cc in(('shL','elL',6,col),('elL','haL',5,col),('shR','elR',6,col),('elR','haR',5,col),('hpL','knL',8,leg),('knL','ftL',6,leg),('hpR','knR',8,leg),('knR','ftR',6,leg)): bone(q[a],q[b],rd,cc)
        ball(q['head'],11,skin); ball(q['nose'],3.5,skin); ball(q['haL'],4.5,skin); ball(q['haR'],4.5,skin)
        lab.append((q['head'],c['who']))
    f='f%d.ppm'%os.getpid(); o.append('W %d %d %f %s'%(W,H,float(os.environ.get('EXPO','1')),f)); subprocess.run(['./rt'],input='\n'.join(o),text=True); im=Image.open(f).convert('RGB'); im.load(); os.remove(f)
    if F['fade']>0: im=im.point(lambda v:int(v*(1-F['fade'])))
    d=ImageDraw.Draw(im); p,l=F['p'],F['l']; fw=[l[i]-p[i] for i in range(3)]; n=math.sqrt(sum(v*v for v in fw)); fw=[v/n for v in fw]; rt=[-fw[1],fw[0],0]; n=math.hypot(*rt[:2]) or 1; rt=[v/n for v in rt]; up=[fw[1]*rt[2]-fw[2]*rt[1],fw[2]*rt[0]-fw[0]*rt[2],fw[0]*rt[1]-fw[1]*rt[0]]; foc=W/2/math.tan(math.radians(F['fov']/2))
    if not os.environ.get('NOLAB'):
        for h,w in lab:
            v=[h[i]-p[i] for i in range(3)]; z=sum(v[i]*fw[i] for i in range(3))
            if z>10: d.text((W/2+foc*sum(v[i]*rt[i] for i in range(3))/z-10,H/2-foc*sum(v[i]*up[i] for i in range(3))/z-foc*20/z-8),w,fill=(255,220,90))
        d.text((4,2),'%.1fs cam %d'%(F['t'],F['shot']),fill=(255,255,255))
    ims.append(im)
S=Image.new('RGB',(cols*W,((len(ims)+cols-1)//cols)*H))
for i,m in enumerate(ims): S.paste(m,(i%cols*W,i//cols*H))
S.save(out)
