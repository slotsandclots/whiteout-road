# steps every sequence at 24 fps: pops in view, jumps, people inside each other / inside cars, camera inside things
import subprocess,json,sys,math
from concurrent.futures import ThreadPoolExecutor
ALL='''n_headlights - 0|n_headlights slip 0|n_headlights pay 0|n_headlights shoot 0|n_headlights shoot 1|n_headlights fight 0|n_headlights fight 1|n_headlights fight 2|r_checkpoint - 0|r_checkpoint ram 0|r_checkpoint ram 1|r_checkpoint pay 0|r_checkpoint talk 0|r_flare - 0|r_flare share 0|n_strangers - 0|n_strangers share 0|n_strangers away 0|n_wolves - 0|n_wolves fire 0|n_wolves shot 0|n_wolves car 0|r_whiteout push 1|r_ice cross 0|r_ice cross 1|n_window - 0|n_window still 0|n_window still 1|n_window horn 0|n_window horn 1|n_window crack 0|n_window drive 0|n_window drive 1|r_walker - 0|r_walker truth 0|r_walker lie 0|r_walker gun 0|r_walker drive 0|r_walker drive 1'''.split('|')
DIM={'minivan':(240,95)}
def one(a):
    e,c,t,mode=a.split(); out=[]
    r=subprocess.run(['./moprev',e,c,t,'check',mode],capture_output=True,text=True)
    fr=[json.loads(l) for l in r.stdout.split('\n') if l[:1]=='{']
    if r.returncode: out.append('CRASH')
    prev=None; seen=set()
    def say(k,*m):
        if k not in seen: seen.add(k); out.append(' '.join(map(str,m)))
    for f in fr:
        P,L=f['p'],f['l']; yaw=math.atan2(L[1]-P[1],L[0]-P[0]); T=f['t']; last=f['shot']==-1
        def inview(o):
            d=math.hypot(o[0]-P[0],o[1]-P[1]); a=(math.atan2(o[1]-P[1],o[0]-P[0])-yaw+math.pi)%(2*math.pi)-math.pi
            return d<4500 and abs(math.degrees(a))<f['fov']/2+math.degrees(math.atan2(30,max(d,1)))
        cur={c['id']:c for c in f['c']}
        same=prev and prev['shot']==f['shot'] and f['fade']<.999
        for i,c in cur.items():
            who=c.get('who',c['k'])
            if same:
                q=prev['cur'].get(i)
                if c['vis'] and inview(c['o']) and (not q or not q['vis']): say((i,'in'),f'{T:.2f}s APPEARS {who} shot {f["shot"]}')
                if q and q['vis'] and not c['vis'] and inview(q['o']): say((i,'out'),f'{T:.2f}s VANISHES {who} shot {f["shot"]}')
                if q and c['vis'] and q['vis'] and c['k']=='person' and not c['sit']:
                    s=math.dist(q['o'],c['o'])*24
                    if s>520 and (inview(c['o']) or inview(q['o'])): say((i,'j'),f'{T:.2f}s JUMPS {who} {s:.0f} cm/s shot {f["shot"]}')
                    if q['sit']!=c['sit'] and inview(c['o']): say((i,'s'),f'{T:.2f}s SITS/STANDS at once {who}')
                    if s>30 and not c.get('ww',1)>.12 and c.get('mw',0)<.05 and inview(c['o']): say((i,'sl'),f'{T:.2f}s SLIDES {who}')
        ppl=[c for c in cur.values() if c['k']=='person' and c['vis']]
        for a_ in range(len(ppl)):
            A=ppl[a_]
            if math.dist(A['o'][:2],P[:2])<45 and abs(A['o'][2]+90-P[2])<110: say((A['id'],'cam'),f'{T:.2f}s CAMERA within 45 cm of {A["who"]} shot {f["shot"]}')
            for B in ppl[a_+1:]:
                if A['sit'] or B['sit']: continue
                d=math.dist(A['o'][:2],B['o'][:2])
                if d<48: say((A['id'],B['id']),f'{T:.2f}s CLOSE {A["who"]}/{B["who"]} {d:.0f} cm shot {f["shot"]}')
        for v in cur.values():
            if v['k']!='veh' or not v['vis'] : continue
            for A in ppl:
                if A['sit']: continue
                dx,dy=A['o'][0]-v['o'][0],A['o'][1]-v['o'][1]; y=math.radians(v['yaw']); lx=dx*math.cos(y)+dy*math.sin(y); ly=-dx*math.sin(y)+dy*math.cos(y)
                if abs(lx)<235 and abs(ly)<88 and A.get('mv')!='lie': say((A['id'],v['id'],'v'),f'{T:.2f}s IN CAR {A["who"]} local {lx:.0f},{ly:.0f} shot {f["shot"]}')
        f['cur']=cur; prev=f
    return a,out,len(fr)
if __name__=='__main__':
    L=sys.argv[2:] or ALL; modes=sys.argv[1].split(',')
    with ThreadPoolExecutor(4) as X:
        for a,o,n in X.map(one,[f'{x} {m}' for m in modes for x in L]): print(a,n,'OK' if not o else ''); [print('   ',x) for x in o[:9]]
