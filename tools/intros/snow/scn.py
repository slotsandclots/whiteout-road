"""Play scene -> a fake intro 'zz' the preview can draw. scn.py scene [shot...|voice name]"""
import json,sys
from common import DATA as R
n,op=sys.argv[1:3]; s=json.load(open(R+'scenes.json'))['scenes'][n]
crew=[c['id'] for c in json.load(open(R+'opening_%s.json'%op))['crew']]
I=json.load(open(R+'intro_%s.json'%op)); st=s['set']
D={k:I[k] for k in('people','moves') if k in I}
D.update(origin=s['origin'],roads=[],rails=[],trees=st.get('trees',dict(count=0,seed=1,area=[0,0,1,1],keep=[])),props=st['props'],lights=st['lights'],sounds=[],weather=[dict(t=0,snow=1,fog=.05)],dry=[],fades=[])
if 'kits' in st: D['kits']=st['kits']
cars=[]
for i,v in enumerate(s.get('vehicles',[])):
    cars.append(dict(id='veh%d'%i,v='snowplow' if v['v']=='hauler' else v['v'],at=v['at'],yaw=v.get('yaw',0),keys=[dict(t=0,at=[*v['at'],v.get('z',0)],rot=[v.get('pitch',0),v.get('yaw',0),v.get('roll',0)])],lamps=[dict(head=v.get('lamps',0),pitch=-3)]))
D['cars']=cars; C=[]
only=s.get('only'); free=('gus','walt')
def put(who,p):
    e=dict(who=who,at=(p['at']+[0])[:3],yaw=p.get('yaw',0),does=[])
    if 'move' in p: e['does']=[dict(t=-p.get('moveAt',0),move=p['move'],**({'mirror':True} if p.get('mirror') else {}),**({'hold':True} if 'moveAt' in p else {}),**{'in':0})]
    C.append(e)
for who,p in zip(crew,s['spots']):
    if only and who not in only or n=='avalanche' and who in free: continue
    put(who,p)
for p in s.get('crowd',[]): put(p['who'],p)
if 'playerseat' not in s: C.append(dict(who='player',at=[*s['player'],0],yaw=0,does=[]))
D['cast']=C
sh=s['shots']+s.get('voices',[])
import math
def down(q):      # the game tips every play picture down by an eighth of its lens, for the text
    d=[b-a for a,b in zip(q['from'],q['look'])]; h=math.hypot(*d[:2]); p=math.atan2(d[2],h)-math.radians(q['fov']*.12); return {**q,'look':[*q['look'][:2],q['from'][2]+h*math.tan(p)]}
D['shots']=[dict(id='s%d'%i,min=1,cams=[{'from':[q['from']],'look':[[q['look'][0],q['look'][1],q['look'][2]]],'fov':q['fov'],'focus':500}]) for i,q in enumerate(map(down,sh))]
D['name']='x'
json.dump(D,open(R+'intro_zz.json','w')); json.dump(json.load(open(R+'moves_%s.json'%op)),open(R+'moves_zz.json','w')); json.dump(json.load(open(R+'opening_%s.json'%op)),open(R+'opening_zz.json','w'))
print(len(sh))
