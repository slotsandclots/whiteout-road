from common import *
rnd=random.Random(5)
WOOD=[.045,.026,.015]; WOOD2=[.075,.045,.026]; DARK=[.02,.02,.025]
P=[];L=[];C=[]
def logs(y,x0,x1,n,z0=16,r=34,jag=0,**k):
    for i in range(n):
        a=x0+(rnd.uniform(0,jag) if jag else 0);b=x1-(rnd.uniform(0,jag) if jag else 0)
        P.append(cyl([(a+b)/2,y,z0+i*r*.94],[r,r,b-a],WOOD if i%2 else WOOD2,rot=[90,0,0],**k))
def logsy(x,y0,y1,n,z0=16,r=34,jag=0,**k):
    for i in range(n):
        b=y1-(rnd.uniform(0,jag) if jag else 0)
        P.append(cyl([x,(y0+b)/2,z0+i*r*.94],[r,r,b-y0],WOOD if i%2 else WOOD2,rot=[0,0,90],**k))
# ---- A: the front steps
logs(-400,-500,600,13); logs(-400,790,1900,13); logs(-400,600,790,4,z0=280)
P+=[box([695,-640,150],[420,8,320],[1,.55,.22],glow=.9),          # the lit room behind the door
    box([592,-384,130],[14,40,262],WOOD2), box([798,-384,130],[14,40,262],WOOD2),
    box([695,-300,14],[560,200,28],WOOD2), box([695,-186,7],[330,60,14],WOOD2),
    cyl([430,-215,150],[24,24,300],WOOD2), cyl([960,-215,150],[24,24,300],WOOD2), box([695,-215,306],[640,30,26],WOOD2),
    box([695,-310,326],[660,260,14],WOOD), snow([695,-310,336],[690,290,44],3),
    snow([340,-330,0],[380,190,90]), snow([1230,-330,0],[620,200,110]), snow([430,250,-4],[260,190,34]), snow([1420,150,-4],[500,300,40]),
    box([497,222,92],[3,9,184],[.35,.05,.03],rot=[8,20,3]), box([513,230,90],[3,9,180],[.35,.05,.03],rot=[-6,20,2]),
    cyl([487,240,60],[2.5,2.5,122],DARK,rot=[9,0,6]), cyl([529,214,60],[2.5,2.5,122],DARK,rot=[-8,0,-5]),
    cyl([664,392,17],[34,34,64],[.05,.07,.11],rot=[90,20,0]), cyl([612,372,15],[30,30,56],[.12,.03,.03],rot=[90,-35,0]), box([690,236,24],[62,24,46],[.06,.05,.04],rot=[0,12,0])]
L+=[dict(at=[695,-600,235],to=[640,160,0],cd=150,radius=2600,cone=36,haze=.9,color=[1,.62,.3],shadow=True,off='hum'),
    dict(at=[695,-205,262],cd=7,radius=900,color=[1,.66,.34],off='hum'),
    dict(at=[640,130,230],to=[330,-60,150],cd=11,radius=900,cone=26,haze=0,color=[1,.68,.38],off='hum'),
    dict(at=[-900,700,900],to=[700,0,60],cd=130,radius=5000,cone=34,haze=.3,color=[.45,.6,1],off='hum')]
cars=[dict(id='shuttle',v='minivan',at=[960,330],yaw=0,paint=[.42,.43,.44],snow=[-45,170,76],lamps=[dict(head=26,tail=2.4,cabin=1.6,off='hum')])]
ROPE=[dict(shape='cylinder',bone='hand_r',at=[-15+a,b,0],rot=[90+r,0,q],size=[2.1,2.1,l],color=[.42,.33,.17]) for a,b,r,q,l in((0,0,0,0,40),(0,2.4,5,4,38),(1,-2.4,-5,-4,39),(0,1.2,-3,6,36),(1,-1.2,4,-6,41),(-22,3.4,7,3,62))]+[dict(shape='cylinder',bone='hand_r',at=[-9,0,0],rot=[90,0,0],size=[7.4,7.4,6],color=[.36,.28,.14])]
bag=lambda c:[dict(shape='cylinder',bone='hand_r',at=[-14,0,0],rot=[0,0,90],size=[30,30,58],color=c)]
C+=[dict(who='priya',at=[318,-54],yaw=-13,coat=[.45,.02,.02],**{'from':'steps','until':'hum'},wears=ROPE,does=[dict(t='steps.rope-0.7',go=[[402,-76]],speed=78),dict(t='steps.rope+0.55',move='rope_out',hold=True)]),
    dict(who='vivian',at=[700,-140],yaw=84,coat=[.3,.24,.16],**{'from':'steps','until':'hum'},wears=[dict(shape='box',bone='hand_l',at=[24,0,0],size=[34,13,48],color=[.075,.04,.024])],does=[dict(t='steps+1.6',go=[[815,15],[1010,40],[1060,190]],speed=66)]),
    dict(who='by_man',at=[430,66],yaw=42,**{'from':'steps','until':'hum'},does=[dict(t='steps-2',move='argue')]),
    dict(who='by_woman',at=[545,165],yaw=224,**{'from':'steps','until':'hum'},does=[dict(t='steps-4.4',move='argue',mirror=True)]),
    dict(who='walt',at=[652,292],yaw=8,coat=[.12,.1,.07],**{'from':'steps','until':'hum'},wears=bag([.05,.08,.06]),does=[dict(t='steps-1.2',move='heave')]),
    dict(who='irene',at=[862,-262,28],yaw=104,coat=[.17,.05,.07],**{'from':'steps','until':'hum'},does=[dict(t='steps-2',move='hug_cold')]),
    dict(who='dale',at=[585,-120],yaw=60,coat=[.55,.17,.02],**{'from':'steps','until':'hum'},does=[dict(t='steps.rope+1.2',face=166,over=.9),dict(t='steps.back+1.3',face=75,over=1.1)])]
# ---- B: the glasses behind the bar
B=-6000
BAR=len(P)
P+=[box([B+140,0,107],[34,190,5],WOOD2), box([B+140,0,60],[30,190,90],WOOD),
    box([B+420,0,150],[6,420,190],[.05,.08,.16],glow=.35), box([B+405,-62,150],[8,7,190],DARK), box([B+405,62,150],[8,7,190],DARK), box([B+405,0,151],[8,420,6],DARK),
    sph([B+330,-44,141],[11,11,13],[1,.6,.26],glow=7), cyl([B+330,-44,152],[17,17,8],DARK)]
puff=lambda at,w,h=None,color=None,op=.5,**k: dict(shape='puff',at=list(at),size=[w,h or w],color=color or [.3,.36,.46],opacity=op,**k)
GL=[.24,.28,.32]
for i in range(8):
    y=-33+i*9.4; id='glass%d'%i; every=.082+.011*((i*5)%4)
    g=grp(id,[B+134+(i%3)*2.5,y,109.6],swing=dict(rot=[1.5+.3*(i%3),0,1.1],every=every))
    if i==4: g['keys']=[dict(t='hum+1.8',at=[B+134,y,109.6],rot=[0,0,0]),dict(t='hum+4.1',at=[B+124.5,y,109.6],rot=[0,8,0]),dict(t='hum+4.45',at=[B+118,y,98],rot=[-70,8,0]),dict(t='hum+4.75',at=[B+108,y,55],rot=[-190,8,0],ease='linear')]
    P.append(g)
    P+= [cyl([0,0,.5],[6.2,6.2,1],GL,**{'in':id}),cyl([0,0,4.5],[.9,.9,8],GL,**{'in':id}),sph([0,0,9.6],[6.8,6.8,6],GL,**{'in':id}),cyl([0,0,12.1],[6.7,6.7,5],GL,**{'in':id})] if i%2==0 else [cyl([0,0,5.2],[6.4,6.4,10.4],GL,**{'in':id}),cyl([0,0,2.6],[6.6,6.6,3.6],[.16,.07,.02],**{'in':id})]
for i in range(6): P.append(cyl([B+151,-46+i*17,121],[7,7,24],[[.02,.05,.03],[.07,.03,.01],[.03,.03,.04]][i%3])); P.append(cyl([B+151,-46+i*17,137],[2.6,2.6,10],DARK))
for q in P[BAR:]:           # only there for its own shot: its lit window showed far behind the front steps
    if 'in' not in q: q.update(on='hum',off='white')
L+=[dict(at=[B+30,-70,168],to=[B+136,0,112],cd=5,radius=420,cone=30,haze=0,color=[.62,.72,1],on='hum',off='white'), dict(at=[B+215,-46,150],cd=2.2,radius=420,color=[1,.62,.3],flicker=.12,on='hum',off='white'), dict(at=[B+300,60,170],to=[B+130,0,112],cd=9,radius=700,cone=30,haze=0,color=[.5,.64,1],on='hum',off='white')]
# ---- C: the ridge
R=14000; F=17000; TH=20; s,c=math.sin(math.radians(TH)),math.cos(math.radians(TH)); LEN=8500
def slope(d,h=0): return [F+d*c-h*s,0,d*s+h*c]
m=slope(LEN/2,-200); P.append(box(m,[LEN,17000,400],SNOW,rot=[TH,0,0],surface='snow_ground',tile=60))
P.append(box(slope(LEN+1500,-340),[3400,17000,400],SNOW,rot=[TH-16,0,0],surface='snow_ground',tile=60))
for i,(d,y,z) in enumerate(((8150,-2700,560),(8300,-1900,720),(7900,3300,620),(8250,4200,860),(6100,-5200,640),(5200,5200,520))):
    q=slope(d,-60);P.append(dict(shape='art',slot='rock_a' if i%2 else 'rock_b',at=[q[0],y,q[2]],rot=[0,(i*67)%360,0],high=z))
# the crack: thin and crooked, from the middle outwards; it opens into a dark step when the snow below it leaves
q=slope(6250,14); P.append(grp('crown',[q[0],0,q[2]],rot=[TH,0,0],off='under'))
for sg in(-1,1):
    y,d=0,0
    for i in range(11):
        l=rnd.uniform(170,330); nd=rnd.uniform(-75,75)-20*(i/11)*(1 if sg>0 else -1); a=math.degrees(math.atan2(-(nd-d),sg*l))*1.0
        ln=math.hypot(l,nd-d)+10; id='line%s%d'%('a' if sg<0 else 'b',i); t0='hum+%.2f'%(5.9+.17*i); t1='hum+%.2f'%(6.1+.17*i); w=30-1.6*i
        yaw=math.degrees(math.atan2(-(nd-d),l*sg)) if sg>0 else math.degrees(math.atan2((nd-d),l))
        P.append(grp(id,[d,y,0],rot=[0,yaw,0],on=t0,**{'in':'crown'},keys=[dict(t=t0,scale=[1,.02,1]),dict(t=t1,scale=[1,1,1],ease='linear'),dict(t='hum+%.2f'%(8.3+.05*i),scale=[1,1,1]),dict(t='hum.end-0.6',scale=[5.5-.3*i,1,1])]))
        P.append(box([0,sg*ln/2,0],[w,ln,26],[.012,.016,.03],**{'in':id}))
        y+=sg*l; d=nd
# the slab: rounded lumps that lie under the surface until it goes, then heave up, break and slide
def run(d,h):
    q=slope(max(d,0),h); return [q[0]+min(d,0),q[2]]
def tumble(d,y,h0,up,go,f,turn,wide=.05):     # under the surface, out of it, and down with the rest
    k=rnd.uniform(-wide,wide)
    def at(dd,h): x,z=run(d-dd,h); return [x,y+dd*k,z]
    r=lambda w:[TH+rnd.uniform(-turn,turn)*w,rnd.uniform(-turn,turn)*w,rnd.uniform(-turn,turn)*w]
    return at(0,h0),[dict(t='hum+%.2f'%go,at=at(0,h0),rot=[TH,0,0]),dict(t='hum+%.2f'%(go+.8),at=at(120*f,up*.6),rot=r(.3)),dict(t='hum.end-0.4',at=at((1500-240*(go-8.3))*f,up),rot=r(1),ease='fall'),dict(t='white+1.0',at=at(4700*f,up),rot=r(3),ease='linear')]
def wave(d): return 8.3+(5750-d)/5000*2.7
for i in range(44):          # what boils along the slope behind the front
    d=5800-4700*(i/43); y=-3900+7800*((i*.618+.3)%1); w=rnd.uniform(900,1700); go=wave(d); k=rnd.uniform(.7,1.05); f=rnd.uniform(.95,1.3)
    def at(dd,h): x,z=run(d-dd,h); return [x,y,z]
    P.append(puff(at(0,-w*.6),w,w*.6,[.27*k,.33*k,.44*k],rnd.uniform(.55,.8),off='under',on='hum+8.0',keys=[dict(t='hum+%.2f'%go,at=at(0,-w*.6),scale=[.3]*3),dict(t='hum+%.2f'%(go+.9),at=at(150*f,w*.05),scale=[1]*3,ease='linear'),dict(t='hum.end-0.4',at=at((1700-240*(go-8.3))*f,w*.25),scale=[1.7]*3,ease='fall'),dict(t='white+1.0',at=at(4800*f,w*.4),scale=[2.2]*3,ease='linear')]))
# the powder: one front, taller than the trees, dark at the foot and torn along the top. It comes down the slope, takes the wood and then the house
P.append(grp('cloud',[22900,0,2050],on='hum+7.8',off='under',keys=[dict(t='hum+7.8',at=[22900,0,1900],scale=[.12]*3),dict(t='hum+9.6',at=[22300,0,1840],scale=[.34]*3,ease='linear'),dict(t='hum.end-2.6',at=[20800,0,1330],scale=[.62]*3,ease='linear'),dict(t='hum.end-1.3',at=[18000,0,380],scale=[.9]*3,ease='linear'),dict(t='hum.end-0.3',at=[15900,0,60],scale=[1.05]*3,ease='linear'),dict(t='white+0.12',at=[14850,0,30],scale=[1.08]*3,ease='linear'),dict(t='white+0.9',at=[13300,0,0],scale=[1.1]*3,ease='linear')]))
for r,(n,z0,z1,w0,w1,k0) in enumerate([(26,-80,260,900,1300,.55),(26,380,820,1000,1500,.8),(24,900,1500,900,1500,1.0),(16,1500,2150,600,1100,1.12)]):
    for i in range(n):
        y=-4300+8600*(i+rnd.uniform(.1,.9))/n; hi=1-.45*(abs(y)/4600)**2; x=abs(y)*.16+r*170+rnd.uniform(-160,160); w=rnd.uniform(w0,w1); k=k0*rnd.uniform(.86,1.14)
        P.append(puff([x,y,rnd.uniform(z0,z1)*hi],w,w*rnd.uniform(.8,1.05),[.25*k,.31*k,.41*k],rnd.uniform(.78,.95) if r<3 else rnd.uniform(.5,.75),**{'in':'cloud'}))
for i in range(9):           # broken trees in it, seen for a moment
    y=rnd.uniform(-1700,1700); r=rnd.uniform(26,58); P.append(cyl([rnd.uniform(-170,60),y,rnd.uniform(40,560)],[r,r,r*rnd.uniform(9,16)],[.03,.022,.016],rot=[rnd.uniform(62,96),rnd.uniform(-75,75),0],**{'in':'cloud'}))
# the great hall before it: a table in front of us, the big window, the porch behind it
XW=R+380; IN=dict(off='under'); BOOM='white+0.12'
P+=[box([R+200,0,-3],[900,1700,6],[.05,.03,.018],**IN), box([XW+150,0,-4],[290,1700,8],WOOD2,**IN)]
logsy(XW,-900,900,3,**IN); logsy(XW,-900,-212,6,z0=112,**IN); logsy(XW,212,900,6,z0=112,**IN); logsy(XW,-900,900,5,z0=304,**IN)
P+=[box([XW-6,0,99],[46,440,8],WOOD2,**IN),box([XW-6,-214,190],[42,12,190],WOOD2,**IN),box([XW-6,214,190],[42,12,190],WOOD2,**IN),box([XW-6,0,288],[42,440,10],WOOD2,**IN),
    cyl([XW+262,-330,150],[24,24,300],WOOD2,**IN),cyl([XW+262,560,150],[24,24,300],WOOD2,**IN),box([XW+262,100,58],[8,1100,8],WOOD2,**IN),box([XW+262,100,96],[9,1100,9],WOOD2,**IN)]
def flies(t0,at,to,rot,dt=.42,e='linear'): return [dict(t=t0,at=at,rot=[0,0,0]),dict(t='white+%.2f'%(float(t0.split('+')[1])+dt),at=to,rot=rot,ease=e)]
for i,(at,size) in enumerate([((XW,-72,150),(7,6,96)),((XW,72,150),(7,6,96)),((XW,-72,240),(7,6,92)),((XW,72,240),(7,6,92)),((XW,-140,196),(7,136,6)),((XW,0,196),(7,138,6)),((XW,140,196),(7,136,6))]):
    P.append(grp('bar%d'%i,at,off='under',keys=flies(BOOM,list(at),[R-60+rnd.uniform(-60,60),at[1]*1.7+rnd.uniform(-60,60),at[2]+rnd.uniform(-90,60)],[rnd.uniform(-260,260),rnd.uniform(-90,90),rnd.uniform(-200,200)],rnd.uniform(.34,.5)))); P.append(box([0,0,0],size,WOOD2,**{'in':'bar%d'%i}))
for i in range(46):          # the glass
    y,z=rnd.uniform(-205,205),rnd.uniform(106,282); id='shard%d'%i; t0='white+%.2f'%rnd.uniform(.12,.17)
    P.append(grp(id,[XW-4,y,z],on=t0,off='under',keys=flies(t0,[XW-4,y,z],[R-50,y*1.9+rnd.uniform(-70,70),z+rnd.uniform(-110,50)],[rnd.uniform(-500,500),rnd.uniform(-300,300),rnd.uniform(-300,300)],rnd.uniform(.26,.5)))); P.append(box([0,0,0],[1.2,rnd.uniform(5,20),rnd.uniform(6,24)],[.5,.62,.78],**{'in':id}))
for i in range(26):          # and the powder through the hole
    y,z=rnd.uniform(-170,170),rnd.uniform(110,280); t0=.12+rnd.uniform(0,.3); id='burst%d'%i; w=rnd.uniform(130,320); k=rnd.uniform(.9,1.25)
    P.append(puff([XW+10,y,z],w,w,[.42*k,.49*k,.6*k],rnd.uniform(.55,.85),on='white+%.2f'%t0,off='under',keys=[dict(t='white+%.2f'%t0,at=[XW+10,y,z],scale=[.3]*3),dict(t='white+%.2f'%(t0+.5),at=[R+rnd.uniform(20,150),y*1.3,z+rnd.uniform(-60,20)],scale=[1.7]*3,ease='linear'),dict(t='white+1.2',at=[R+rnd.uniform(20,80),y*1.4,130],scale=[2.3]*3,ease='linear')]))
P+=[grp('beam',[R+190,300,330],rot=[0,0,0],off='under',keys=[dict(t='white+0.2',at=[R+190,300,330],rot=[0,0,0]),dict(t='white+0.62',at=[R+150,150,120],rot=[8,14,38],ease='fall')]),box([0,-150,0],[26,760,30],WOOD,**{'in':'beam'})]
P+=[grp('hang',[R+268,-128,300],off='under',swing=dict(rot=[3.5,0,2.5],every=1.9)),cyl([0,0,-22],[1.4,1.4,44],DARK,**{'in':'hang'}),cyl([0,0,-46],[15,15,5],DARK,**{'in':'hang'}),sph([0,0,-58],[10,10,15],[1,.6,.26],glow=8,levels=[['hum+8.5',1],['hum+9',.75],['white+0.1',.7],['white+0.2',0]],flicker=.2,phase=2,**{'in':'hang'}),cyl([0,0,-69],[15,15,4],DARK,**{'in':'hang'})]
P+=[box([R+160,0,73],[176,330,6],WOOD2,**IN),box([R+160,0,60],[150,300,18],WOOD,**IN)]
for i,(x,y,hh,ww) in enumerate([(196,-44,12,7),(214,38,16,6.6),(178,72,11,7),(226,-92,16,6.6)]):
    id='cup%d'%i; P.append(grp(id,[R+x,y,76],off='under',swing=dict(rot=[1.1,0,1.4],every=.093+.012*i),keys=[dict(t='white+0.1',at=[R+x,y,76],rot=[0,0,0]),dict(t='white+0.5',at=[R+x-190,y*1.6,40],rot=[190,30,60],ease='linear')]))
    P+=[cyl([0,0,hh*.3],[ww,ww,hh*.6],[.16,.07,.02] if i%2==0 else GL,**{'in':id}),cyl([0,0,hh*.8],[ww*1.03,ww*1.03,hh*.4],GL,**{'in':id})]
P+=[cyl([R+205,2,77],[25,25,1.6],[.45,.44,.4],**IN),cyl([R+170,-88,77],[25,25,1.6],[.45,.44,.4],**IN),box([R+150,38,77.5],[16,22,2.4],[.35,.33,.28],rot=[0,24,0],**IN)]
L+=[dict(at=[13500,-7500,5200],to=[21500,0,1300],cd=9000,radius=20000,cone=38,haze=.1,color=[.5,.64,1],on='hum',off='under'),
    dict(at=[R+268,-128,240],cd=9,radius=900,color=[1,.62,.3],on='hum',off='under',flicker=.2,phase=2,shadow=True,levels=[['hum+8.5',1],['hum+9',.75],['white+0.1',.7],['white+0.2',0]]),
    dict(at=[XW+120,120,270],cd=6,radius=700,color=[1,.66,.34],on='hum',off='under',flicker=.1,levels=[['white+0.05',1],['white+0.12',0]])]
C+=[dict(who='priya',at=[XW+160,6],yaw=4,coat=[.45,.02,.02],**{'from':'hum','until':'under'},does=[dict(t='hum.shout-1.1',go=[[XW+118,30],[XW+66,34]],speed=125),dict(t='hum.shout-0.2',face=180,over=.4),dict(t='hum.shout',move='glass_shout'),dict(t='hum.end-1.5',go=[[XW+130,340],[XW+120,900]],speed=290)]),
    dict(who='dale',at=[R+306,-142],yaw=14,coat=[.55,.17,.02],**{'from':'hum','until':'under'},does=[dict(t='hum+8.3',move='step_back',hold=True),dict(t='white-0.35',move='recoil_back',rate=1.7,hold=True)]),
    dict(who='irene',at=[R+292,172],yaw=-10,coat=[.17,.05,.07],**{'from':'hum','until':'under'},does=[dict(t='hum+7.0',move='hand_mouth',hold=True),dict(t='white-0.15',move='recoil',rate=1.6,hold=True,mirror=True)])]
# ---- D: what is left of the hall
H=8000
P+=[box([H+500,-270,2],[1750,540,5],[.05,.03,.018]), box([H+500,-290,446],[1760,540,26],WOOD), snow([H+500,-300,470],[1800,600,80],5)]
logs(-556,H-350,H+1350,13); logsy(H+1330,-540,250,12,jag=230); logsy(H-330,-540,500,12)
P+=[snow([H+700,1260,-200],[3200,1900,1240],14), snow([H+1000,560,-20],[700,420,130],4), snow([H+260,330,-12],[420,260,84],3), snow([H+950,-420,-8],[360,220,70],3), snow([H+430,-450,-10],[300,200,60],3),
    box([H+620,-20,430],[34,34,1000],WOOD2,rot=[90,0,0]),
    box([H+980,210,235],[26,30,560],WOOD2,rot=[24,0,-42]), box([H+1120,120,190],[24,26,520],WOOD,rot=[-30,0,-34]), box([H+760,330,60],[24,24,420],WOOD2,rot=[80,35,0]),box([H+890,262,24],[20,24,300],WOOD,rot=[86,70,0]),
    cyl([H+980,-500,215],[30,30,430],WOOD2)]
# the table over us
P+=[box([H+15,10,73],[185,118,6],WOOD2), box([H+15,-44,64],[176,5,12],WOOD), box([H+15,64,64],[176,5,12],WOOD)]
P+=[box([H+x,10+y,35],[9,9,70],WOOD2) for x in(-70,100) for y in(-50,50)]
P+=[snow([H+26,34,-10],[120,170,52],1),snow([H-6,-30,-12],[96,60,60],1),snow([H+66,62,-4],[120,70,34],1), snow([H+128,-60,-6],[130,80,30],1), box([H+236,176,20],[42,42,5],WOOD2,rot=[62,20,0]), box([H+220,199,16],[5,5,46],WOOD2,rot=[70,40,0]),
    cyl([H+186,-42,1.5],[20,20,1.6],[.5,.5,.48],rot=[4,0,3])]
P+=[grp('lantern',[H+620,-168,418],swing=dict(rot=[8,0,5],every=3.4)), cyl([0,0,-110],[1.6,1.6,220],DARK,**{'in':'lantern'}), cyl([0,0,-222],[17,17,5],DARK,**{'in':'lantern'}), cyl([0,0,-252],[18,18,5],DARK,**{'in':'lantern'}), sph([0,0,-238],[11,11,18],[1,.6,.24],glow=9,**{'in':'lantern'})]
P.append(box([H+842,198,22],[210,16,13],WOOD2,rot=[0,70,0]))
for i,(x,y,z,l,w,pi,ya,ro) in enumerate([(410,-210,34,250,13,12,-62,8),(452,-150,22,210,11,-7,-24,20),(500,-255,58,190,15,38,-80,0),(640,-222,14,200,14,4,8,12),(470,150,12,170,10,-5,34,5),(610,176,20,200,12,8,-18,30),(560,-210,16,150,24,3,15,4),(400,-84,9,120,22,2,-36,6)]):
    P.append(box([H+x,y,z],[l,w,w*.42 if w>20 else w*.8],WOOD2 if i%2 else WOOD,rot=[pi,ya,ro]))
# what came down with the roof: planks stuck in the snow, across their feet and right in front of us, all broken off short
for i,(x,y,z,l,w,pi,ya,ro) in enumerate([(742,-128,16,150,17,6,96,10),(676,-112,22,118,12,-14,62,24),(700,-196,30,170,20,26,18,-12),(612,-128,20,128,14,-10,128,8),(768,-218,46,140,13,52,150,0),
        (792,56,24,190,22,12,20,-14),(752,176,34,150,15,38,78,10),(668,214,20,170,18,-9,-28,20),(866,96,40,110,13,52,-60,0),(560,196,30,150,16,24,-70,12),
        (352,-96,12,120,18,5,64,-16),(356,-30,14,110,12,5,30,0),(330,236,16,130,18,-10,100,14)]):
    id='plank%d'%i; P.append(grp(id,[H+x,y,z],rot=[pi,ya,ro])); P.append(box([0,0,0],[l,w,w*.32],[WOOD,WOOD2,[.1,.066,.04]][i%3],**{'in':id}))
    for sg in(-1,1):          # splintered ends
        for q in range(3): e=rnd.uniform(8,24); P.append(box([sg*(l/2+e*.35),(q-1)*w*.32,0],[e,w*.2,w*.24],[.13,.09,.055],rot=[rnd.uniform(-7,7),rnd.uniform(-9,9),0],**{'in':id}))
    if i%2==0: P.append(snow([rnd.uniform(-20,20),0,w*.2],[l*.6,w*.95,7],1,**{'in':id}))
# snow over their feet and laps' edge, in lumps that lie on each other, not in domes
for cx_,cy_,n,rr in((748,-116,15,62),(700,2,11,48),(846,250,13,70),(640,112,10,60),(420,60,12,86)):
    for q in range(n):
        a,rd=rnd.uniform(0,6.28),rr*rnd.random()**.6; r=rnd.uniform(11,30); X,Y=H+cx_+rd*math.cos(a),cy_+rd*math.sin(a)*.8
        P.append(snow([X,Y,rnd.uniform(2,9)],[r*rnd.uniform(1,1.5),r,r*.75],1,rot=[rnd.uniform(-25,25),rnd.uniform(0,90),rnd.uniform(-20,20)]) if q%4 else box([X,Y,rnd.uniform(1,5)],[r*.9,r*.7,r*.5],SNOW,surface='snow_ground',tile=1,rot=[rnd.uniform(-35,35),rnd.uniform(0,90),rnd.uniform(-35,35)]))
# a second lantern, stood in the snow where Dale works: it lights his face from below and beside
P+=[cyl([H+800,248,8],[14,14,4],DARK),cyl([H+800,248,30],[15,15,4],DARK),sph([H+800,248,19],[9,9,14],[1,.6,.24],glow=7)]
P+=[snow([H+440,-230,-8],[270,170,82],2,rot=[0,20,0]),snow([H+585,-190,-8],[210,150,52],2),snow([H+520,100,-10],[260,170,58],2,rot=[0,-24,0]),snow([H+640,-250,2],[160,120,64],2),snow([H+812,-206,0],[150,110,58],2),snow([H+752,-20,-6],[170,110,30],2)]
for i in range(16):          # clods and splinters
    x,y=H+rnd.uniform(330,860),rnd.uniform(-260,170); r=rnd.uniform(9,30)
    P.append(snow([x,y,r*.2],[r*rnd.uniform(1,1.6),r,r*.7],1,rot=[0,rnd.uniform(0,90),0]) if i%3 else box([x,y,3],[rnd.uniform(30,80),5,3],WOOD2,rot=[rnd.uniform(-8,8),rnd.uniform(0,180),0]))
L+=[dict(at=[H+850,560,235],cd=1.1,radius=330,color=[1,.16,.05],flicker=.1,on='under'),   # the shuttle's lamps, through the snow it lies under
    dict(at=[H+800,246,44],cd=2.2,radius=480,color=[1,.6,.28],flicker=.12,phase=1,on='under'),dict(**{'in':'lantern'},at=[0,0,-238],cd=16,radius=1900,color=[1,.6,.28],shadow=True,haze=1.1,flicker=.14,on='under'),
    dict(at=[H+500,1500,1500],to=[H+800,150,40],cd=190,radius=4200,cone=26,haze=1.5,color=[.48,.62,1],shadow=True,on='under'),
    dict(at=[H+120,-150,60],to=[H+245,-6,85],cd=3.2,radius=420,cone=30,haze=0,color=[1,.66,.36],on='under',off='ring'),
    dict(at=[H+60,-80,330],to=[H+640,40,60],cd=5,radius=1500,cone=44,haze=0,color=[.5,.64,1],on='under')]
PX,PY=H+700,104; import math as _m
yw=150; fx,fy=_m.cos(_m.radians(yw)),_m.sin(_m.radians(yw))
P.append(grp('probe',[PX+33*fx,PY+33*fy,0],on='under',keys=[dict(t='ring',at=[PX+33*fx,PY+33*fy,0]),dict(t='ring+0.8',at=[PX+33*fx,PY+33*fy,-20]),dict(t='ring+1.7',at=[PX+33*fx,PY+33*fy,0])]))
P.append(cyl([0,0,100],[2.2,2.2,230],[.5,.12,.03],**{'in':'probe'}))
IX,IY,VX,VY=H+700,-46,H+800,-158
P+=[box([IX-14,IY-22,20],[110,60,32],WOOD2,rot=[0,28,0])]                      # the kitchen step, with her jars
KN=[ring for ring in (.9,1.32,1.74,10.0,10.42,10.84)]
def hop(at,h,late=0):
    out=[dict(t='ring',at=at)]
    for q in KN:
        q+=late; g=h*(1.6 if q>5 else 1); out+=[dict(t='ring+%.3f'%q,at=at,ease='linear'),dict(t='ring+%.3f'%(q+.07),at=[at[0],at[1],at[2]+g]),dict(t='ring+%.3f'%(q+.17),at=at,ease='fall')]
    return out
for k,(dx,dy,hh) in enumerate([(-52,-4,14),(-40,-14,12),(-58,14,13),(48,22,14),(56,8,11),(38,34,13)]):
    at=[IX+dx,IY+dy,5+hh/2]; id='jar%d'%k
    P.append(grp(id,at,keys=hop(at,2.6+.5*(k%3),.012*k))); P.append(cyl([0,0,0],[9,9,hh],[[.2,.09,.03],[.12,.14,.06],[.22,.2,.15]][k%3],**{'in':id}))
for k in range(9):           # dust out of the boards at every knock: under the floor until then
    x,y=H+rnd.uniform(430,800),rnd.uniform(-190,60); w=rnd.uniform(46,84); lo,hi=[x,y,-90],[x,y,rnd.uniform(2,14)]; ks=[dict(t='ring',at=lo)]
    for q in KN:
        q+=rnd.uniform(0,.03); up=hi[2]+(9 if q>5 else 0); ks+=[dict(t='ring+%.3f'%q,at=lo,ease='linear'),dict(t='ring+%.3f'%(q+.09),at=[x,y,up],ease='linear'),dict(t='ring+%.3f'%(q+.38),at=[x,y,-90],ease='fall')]
    P.append(puff(lo,w,w*.8,[.2,.17,.14],.38,on='ring',keys=ks))
for k in range(36):          # and powder sifting down through the roof, more and more
    x,y=H+rnd.uniform(620,1000),rnd.uniform(-240,60); t0=10.05+.12*k; w=rnd.uniform(90,190)
    P.append(puff([x,y,560],w,w*rnd.uniform(.8,1.1),[.2,.225,.27],.13,on='ring',keys=[dict(t='ring',at=[x,y,560]),dict(t='ring+%.2f'%t0,at=[x,y,560]),dict(t='ring+%.2f'%(t0+1.5),at=[x,y,-120],ease='linear')]))
BX_,BY_=H+548,-104          # one loose board: it lifts at every knock, as if somebody pushed from below
ks=[dict(t='ring',rot=[0,84,0])]
for q in KN:
    up=9.5 if q>5 else 6; ks+=[dict(t='ring+%.3f'%q,rot=[0,84,0],ease='linear'),dict(t='ring+%.3f'%(q+.06),rot=[up,84,0],ease='linear'),dict(t='ring+%.3f'%(q+.27),rot=[0,84,0],ease='fall')]
P+=[box([BX_+7,BY_+66,4.4],[21,128,2],[.004,.003,.003],rot=[0,-6,0]),grp('board',[BX_,BY_,6.6],keys=ks),box([66,0,0],[132,19,3],[.085,.055,.034],**{'in':'board'})]
A='chair'; P.append(grp(A,[VX,VY,4],rot=[0,160,0]))
CH=[.09,.028,.022]
P+=[box([-6,0,30],[62,66,30],CH,**{'in':A}),box([-42,0,68],[16,72,96],CH,rot=[8,0,0],**{'in':A}),box([-4,-38,44],[62,13,30],CH,**{'in':A}),box([-4,38,44],[62,13,30],CH,**{'in':A}),box([24,0,69],[13,46,30],[.075,.04,.024],**{'in':A}),box([24,0,86],[3,12,3],DARK,**{'in':A})]
def hall(a,b,ir,vi):
    e={'from':a}
    if b: e['until']=b
    return [dict(who='irene',at=[IX,IY,4],yaw=118,coat=[.17,.05,.07],does=[ir],**e), dict(who='vivian',at=[VX,VY,4],yaw=160,coat=[.3,.24,.16],does=[vi],**e)]
C+=hall('under','ring',dict(t='under-1.5',move='sort_jars'),dict(t='under-2',move='hold_case'))+hall('ring',None,dict(t='ring',ready='ring',move='sort_hear',hold=True,**{'in':0}),dict(t='ring',ready='ring',move='case_hear',hold=True,**{'in':0}))
C+=[dict(who='player',at=[H-58,10],yaw=0,**{'from':'under','until':'ring'},does=[dict(t='under-1',move='dig_prone')])]
C+=[dict(who='priya',at=[H+165,-250],yaw=82,coat=[.45,.02,.02],unsteady=1,**{'from':'under','until':'ring'},does=[dict(t='under-1',move='arm_held'),dict(t='under.table-0.25',stop=True),dict(t='under.table-0.2',go=[[H+252,-6]],speed=80),dict(t='under.breathe-0.55',face=180,over=.7),dict(t='under.breathe-0.35',move='crouch_look'),dict(t='under.breathe.said+1.9',go=[[H+290,112],[H+600,56]],speed=94)]),
    dict(who='dale',at=[H+880,184],yaw=160,coat=[.55,.17,.02],**{'from':'under','until':'ring'},does=[dict(t='under-1',move='heave')]),
    dict(who='priya',at=[PX,PY],yaw=yw,coat=[.45,.02,.02],**{'from':'ring'},does=[dict(t='ring',ready='ring',move='probe_hear',mirror=True,hold=True,**{'in':0})]),
    dict(who='dale',at=[H+880,184],yaw=160,coat=[.55,.17,.02],**{'from':'ring'},does=[dict(t='ring-3.6',move='heave'),dict(t='ring+1.2',stop=True),dict(t='ring+2.0',move='look_down',hold=True),dict(t='ring+5.7',**{'in':0},move='hear_horn',hold=True)])]
S=[dict(id='steps',lead=1.2,tail=1.3,min=9,talk=[say('skis','stranger_woman','They cost more than the car.',label='Guest'),say('seats','walt','Then sit on them. People first.',.2),say('rope','priya','Dale. Who took my rope down?',.4),say('run','dale','They paid for one run, Priya.',.4),say('back','priya','And how many came back?',.4)],cams=[{'from':[[1530,90,150],[1500,40,150]],'look':[[600,60,112],[600,40,112]],'mm':32,'focus':800},{'t':'steps.rope-0.25','from':[[840,-23,152]],'look':[[440,-84,138]],'mm':42,'focus':400}]),
   dict(id='hum',lead=1.2,tail=.7,min=14.2,talk=[say('hear','irene','Listen. The glasses.'),say('wind','dale','It\'s the wind.',1.3),say('nowind','irene','There isn\'t any wind.',.2),radio('shout','avalanche_priya',.7)],cams=[{'from':[[B+2,-2,121]],'look':[[B+136,0,118]],'mm':85,'focus':136},{'t':'hum+5.2','from':[[R-10,0,122]],'look':[[R+600,0,170]],'mm':28,'focus':2000}]),
   dict(id='white',min=4.4,cams=[{'from':[[R,0,122],[R-10,0,118]],'look':[[R+600,0,174],[R+600,0,168]],'mm':28,'focus':400,'shake':2.2}]),
   dict(id='under',lead=1.8,tail=1.4,min=13,talk=[say('count','priya','Nobody move. I\'m counting.'),say('table','irene','Somebody\'s breathing. Under the table.',.4),say('breathe','priya','Then keep breathing. I\'ll come back.',.7),say('where','vivian','Where is the shuttle?',1.6),say('walt','priya','Walt was in it.',.9)],cams=[{'from':[[H-42,8,30],[H-38,8,31]],'look':[[H+600,-20,108],[H+600,-10,112]],'mm':24,'focus':640,'roll':[15,11],'shake':.08}]),
   dict(id='ring',lead=2.0,tail=1.9,min=14,talk=[say('gus','irene','That\'s under the floor.',.3),say('that','dale','That one isn\'t.',1.8),say('done','vivian','Is it over?',2.6),say('no','priya','No.',.5)],cams=[{'from':[[H+168,150,50],[H+200,146,52]],'look':[[H+760,28,102],[H+760,28,104]],'mm':32,'focus':560,'roll':[-3,-1],'shake':.05}])]
D=dict(note="The acted intro of the Avalanche opening. Format: docs/intro-format.md. Centimetres. Four places far apart, switched on for their own shots where another could be seen: the front steps (x 0 to 2000), the bar (-6000), the ruined hall (8000) and the hall window before the slide (camera at 14000) with the slope behind it (foot at 17000). Whoever is under the snow, Gus and Walt, is only heard.",
 name='the avalanche: thin as a pencil mark',moves='moves_avalanche.json',origin=[0,262000,0],
 people=dict(priya=dict(like='rider2',crew=True,tint=dict(Top=[.42,.015,.02],Bottom=[.025,.025,.03])),by_man=dict(like='rider1',tint=dict(Top=[.06,.07,.1],Bottom=[.04,.04,.045])),by_man2=dict(like='rider3',tint=dict(Top=[.1,.12,.09])),by_woman=dict(like='rider4',tint=dict(Top=[.14,.1,.05],Bottom=[.03,.03,.035]))),
 roads=[],rails=[],trees=dict(count=130,seed=41,area=[-1200,-5200,17600,5200],keep=[[-1300,-1500,2300,900],[6600,-1800,10900,3400],[12800,-1000,17700,1000]]),
 shots=S,cars=cars,props=P,lights=L,cast=C,
 sounds=[],
 weather=[dict(t=0,snow=1,fog=.042,haze=[.036,.045,.066]),dict(t='hum',snow=.7,fog=.012,haze=[.036,.045,.066]),dict(t='white',snow=1,fog=.05,haze=[.036,.045,.066]),dict(t='under',snow=1,fog=.085,haze=[.036,.045,.066])],
 dry=[{'box':[H-340,-560,0,H+1340,-5,450],'from':'under'},{'box':[B-60,-250,0,B+430,250,300],'from':'hum','until':'hum+5.2'},{'box':[R-300,-900,0,XW,900,460],'from':'hum+5.2','until':BOOM}],
 fades=[[0,1.6,1,0],['white+0.55','white+0.68',0,1],['under','under+2.6',1,0],['ring.no.said+0.44','ring.no.said+0.48',0,1]])
import snd; D['make']=snd.AVA_MAKE; D['sounds']=snd.AVA
dump(D,DATA+'intro_avalanche.json')
