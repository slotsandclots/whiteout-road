import json,math,sys
H={'hold_kneel':122,'sit_fire':135,'probe_up':185,'dig_kneel':125,'sit_jar':130,'case_hear':130,'mara_torch':188,'sam_chair':135,'irene_pot':185,'toby_stand':178,'agnes_ledger':185,'conrad_lid':190,'june_door':185,'emil_tie':125,'irene_tray':185,'vivian_case':185,'sit_door':130,'lie_reach':45,'beat_pot':180,'press_chest':130,'rope_ready':185,'kneel_lift':120,'kneel_by':120,'pew_roof':135,'lie_hurt':30,'lie_still':30,'pinned':75}
TOP=0.74
def proj(c,p,tilt=.12):
    F,L,f=c['from'],c['look'],c['fov']; d=[L[k]-F[k] for k in range(3)]
    yaw=math.atan2(d[1],d[0]); pit=math.atan2(d[2],math.hypot(d[0],d[1]))-math.radians(f*tilt)
    q=[p[k]-F[k] for k in range(3)]; x=q[0]*math.cos(yaw)+q[1]*math.sin(yaw); y=-q[0]*math.sin(yaw)+q[1]*math.cos(yaw)
    X=x*math.cos(pit)+q[2]*math.sin(pit); Z=-x*math.sin(pit)+q[2]*math.cos(pit)
    if X<25: return None
    t=math.tan(math.radians(f/2)); return y/X/t, Z/X/(t*9/16)/TOP, X
def people(v):
    P=[]
    if v.get('player'): P.append(('YOU',v['player'][0],v['player'][1],(v['player']+[0])[2] if len(v['player'])>2 else 0,188,None,0))
    for i,s in enumerate(v.get('spots') or []):
        a=s['at']; z=a[2] if len(a)>2 else 0
        h=H.get(s.get('move'),s['sit']+88 if 'sit' in s else 190); P.append((str(i),a[0],a[1],z,h,s.get('yaw') ,1))
    for e in v.get('crowd',[]):
        a=e['at']; P.append(('c:'+e['who'],a[0],a[1],a[2] if len(a)>2 else 0,H.get(e.get('move'),185),e.get('yaw'),2))
    p=v.get('pinned')
    if p and 'at' in p: P.append(('pin',p['at'][0],p['at'][1],0,75,p.get('yaw'),1))
    return P
def rep(c,v):
    out=[];bad=[]
    R=[]
    for n,x,y,z,h,yaw,k in people(v):
        a=proj(c,(x,y,z+h)); 
        if not a: continue
        e=proj(c,(x,y,z+h-14)); R.append((n,a,e,k,yaw,x,y))
    for n,a,e,k,yaw,x,y in R:
        w=26/a[2]/math.tan(math.radians(c['fov']/2)); 
        if abs(a[0])-w>1: continue
        s='%s x%.2f top%.2f d%d'%(n,a[0],a[1],a[2])
        hid=[m for m,b,be,kk,_,_,_ in R if b[2]<a[2]-15 and abs(b[0]-a[0])<20/b[2]/math.tan(math.radians(c['fov']/2)) and b[1]>e[1]]
        fl=[]
        if a[1]>0.97: fl.append('CUT')
        if abs(a[0])+w*.5>1: fl.append('EDGE')
        if a[2]<150: fl.append('NEAR')
        if hid: fl.append('HID<'+','.join(hid))
        if yaw is not None:
            to=math.degrees(math.atan2(c['from'][1]-y,c['from'][0]-x)); o=abs((to-yaw+180)%360-180)
            if o>115: fl.append('back%d'%o)
        out.append(s+(' ['+' '.join(fl)+']' if fl else ''))
    return out
if __name__=='__main__':
    d=json.load(open(sys.argv[1]))['scenes']
    for k,v in d.items():
        if v.get('seated'): continue
        print('##',k)
        for i,c in enumerate(v['shots']): print('  shot',i,'; '.join(rep(c,v)))
        for c in v.get('voices',[]): print('  voice',c['who'],'; '.join(rep(c,v)))
