from common import *
rnd=random.Random(11)
ICE=[.07,.095,.125]; TRACK=[.018,.026,.038]; DARK=[.02,.02,.025]; WOOD=[.05,.03,.018]; RED=[.4,.02,.015]
P=[];L=[];C=[];K=[]
from snd import TI,BO,JO   # the last shot: the cab from outside, the boots, Joss
V=850.0   # cm a second
# Places along the ice, x only: the drive, the stop, the flags, the crack; the shore
X1,X2,X3,X4=0,30000,52000,90000
def road(x0,x1):
    P.append(box([(x0+x1)/2,0,.6],[x1-x0,1180,2.4],ICE,surface='ice'))
    x=x0
    while x<x1:            # old pressure cracks, white and healed, wandering across
        y=rnd.uniform(-520,520); a=rnd.choice((-1,1))*rnd.uniform(35,80) if rnd.random()<.6 else rnd.uniform(-14,14); px=x; k=rnd.uniform(.7,1.2)
        for j in range(rnd.randint(3,5)):
            l=rnd.uniform(120,330); b=a+rnd.uniform(-26,26); ex,ey=px+l*math.cos(math.radians(b)),y+l*math.sin(math.radians(b))
            if abs(ey)>575: break
            P.append(box([(px+ex)/2,(y+ey)/2,1.35],[l+3,rnd.uniform(1.6,5.5),1.4],[.3*k,.36*k,.42*k],rot=[0,b,0])); px,y=ex,ey
        x+=rnd.uniform(420,1100)
    for sy in(-1,1):       # what the plough threw aside: a low bank with broken lumps on it, never two alike
        x=x0
        while x<x1:
            l=rnd.uniform(1500,3400); P.append(snow([x+l/2,sy*rnd.uniform(730,840),-16],[l,rnd.uniform(300,520),rnd.uniform(56,96)],4,rot=[rnd.uniform(-.6,.6),rnd.uniform(-3,3),0])); x+=l*rnd.uniform(.2,.34)
        x=x0
        while x<x1:
            w=rnd.uniform(38,150); Y=sy*rnd.uniform(590,760); P.append(snow([x,Y,rnd.uniform(0,12)],[w*rnd.uniform(1.3,2.4),w,w*rnd.uniform(.3,.5)],1,rot=[rnd.uniform(-14,14),rnd.uniform(-60,60),0]) if rnd.random()<.45 else box([x,Y,rnd.uniform(6,26)],[w*rnd.uniform(.7,1.2),w*rnd.uniform(.4,.8),rnd.uniform(8,18)],[.3,.36,.42] if rnd.random()<.4 else SNOW,rot=[rnd.uniform(-32,32),rnd.uniform(0,180),rnd.uniform(-32,32)],**({'surface':'snow_ground','tile':1}))); x+=rnd.uniform(200,640)
    x=x0
    while x<x1:            # snow snaking over it with the wind: thin streaks, all the same way, in bunches
        y=rnd.uniform(-420,420); a=rnd.uniform(9,17)
        for j in range(rnd.randint(2,5)):
            l=rnd.uniform(260,1150); q=snow([x+rnd.uniform(-260,260),y+j*rnd.uniform(22,60),1.7],[l,rnd.uniform(5,19),1.6],2,rot=[0,a+rnd.uniform(-3,3),0])
            if min(abs(q['at'][0]-90000),abs(q['at'][0]-95400))>1300+l/2 or abs(q['at'][1])>420: P.append(q)
        x+=rnd.uniform(330,900)
road(X1-4200,X1+17500); road(X2-3600,X2+13500); road(X3-3000,X3+16500); road(X4-7000,X4+10200)
def flag(x,y):
    P.append(cyl([x,y,95],[4.5,4.5,190],[.1,.075,.05],rot=[rnd.uniform(-4,4),0,rnd.uniform(-5,5)])); P.append(box([x-24,y+3,172],[46,1.5,30],RED,rot=[-8,rnd.uniform(4,18),0]))
for i in range(9): flag(X1-1900+i*1900,-545); flag(X1-1000+i*1900,545)
for i in range(6): flag(X2-1800+i*1600,560 if i%2 else -560)
# flags: every one, every other, none
for d in(300,1100,1900,2700): flag(X3+d,-540); flag(X3+d+400,540)
flag(X3+3900,-540); flag(X3+5500,540)
# somebody else's tracks run beside ours, and stop
for y in(-262,-90): P.append(box([X1+4300,y-120,2.1],[13000,30,.8],TRACK))
# ---- the truck: one vehicle, moved between places on the cuts
def lin(t,x,z=0,p=0,roll=0,yaw=0,**k): return dict(t=t,at=[x,85,z],rot=[p,yaw,roll],**k)
keys=[lin('drive',X1),lin('drive.end-0.002',X1+V*20,ease='linear')]  # rewritten below with real speeds
def run(shot,x,sec,v=V): return [lin(shot,x),lin('%s+%g'%(shot,sec),x+v*sec,ease='linear')]
def brake(shot,t0,x,v,dur,n=8):
    out=[]
    for i in range(1,n+1):
        u=i/n; out.append(lin('%s+%g'%(shot,round(t0+dur*u,3)),x+v*dur*(u-u*u/2),ease='linear'))
    return out
STOPX=X2+600+V*.6+V*4.4/2
CR=X4; STOP4=CR-1500
KC=9.55                    # the crack's own clock: the line opens 3.2 s into the shot
TC=6.35; CUT=4.6            # the line opens; the cut to the truck from the side
def cs(x): return 'crack+%g'%round(KC-x,3)
keys=[lin('drive',X1),lin('drive.end-0.001',X1+10800,ease='linear')]
keys+=[lin('pickup',X2+600,ease='linear'),lin('pickup+0.6',X2+600+V*.6,ease='linear')]+brake('pickup',.6,X2+600+V*.6,V,4.4)+[lin('pickup.end-0.001',STOPX,ease='linear')]
keys+=[lin('flags',X3,ease='linear'),lin('flags.end-0.001',X3+9800,ease='linear')]
VS=V*.6; S4=STOP4-VS*1.5/2
keys+=[lin('crack',S4-VS*3.2,ease='linear'),lin(cs(TC-.05),S4,ease='linear')]
for i in range(1,7): u=i/6; keys.append(lin(cs(TC-.05-1.5*u),S4+VS*1.5*(u-u*u/2),ease='linear'))
keys+=[lin(cs(4.3),STOP4),lin(cs(2.6),STOP4-14,-20,5.2),lin(cs(1.9),STOP4-26,-24,6.0,1),lin(cs(-1.4),STOP4-185,-64,13.2,4),lin('ring-0.001',STOP4-192,-66,13.4,4.4,ease='linear'),lin('ring',STOP4-200,-76,13.8,10,-9,ease='linear'),lin('ring.end',STOP4-245,-98,15.2,13,-9,ease='linear')]
TR={'in':'truck'}
K.append(dict(id='truck',v='snowplow',at=[X1,85],yaw=0,keys=keys,lamps=[dict(head=95,pitch=-3),dict(cabin=.35,off='pickup+6.4'),dict(cabin=.5,on='pickup+6.4',off='crack'),dict(cabin=.5,on='crack')]))
P+=[box([612,s*84,194.5],[1.6,21,10],[1,.88,.68],glow=11,**TR) for s in(-1,1)]
P+=[box([-1604,s*92,112],[6,26,14],[1,.04,.02],glow=3,**TR) for s in(-1,1)]
BX=[.21,.22,.225]; RIB=[.15,.155,.16]   # the trailer: a ribbed box with doors, tape and its own wheels, on a drawbar
P+=[box([-1080,0,226],[1040,240,216],BX,**TR),box([-1080,0,96],[1000,96,30],DARK,**TR),snow([-1080,8,334],[1080,226,38],3,**TR),snow([-820,-30,336],[420,150,42],2,**TR)]
P+=[box([-1080+i*86.6,s*121,226],[6,5,210],RIB,**TR) for i in range(-6,7) for s in(-1,1)]+[box([-1080,s*121.5,z],[1040,6,9],RIB,**TR) for s in(-1,1) for z in(122,331)]
P+=[box([-1005+i*-104+260,s*125,122],[36,1,5],[.5,.03,.02] if i%2 else [.6,.6,.6],**TR) for i in range(9) for s in(-1,1)]
P+=[box([-1602,s*59,226],[5,113,204],[.24,.25,.255],**TR) for s in(-1,1)]+[cyl([-1607,s*y,226],[3.4,3.4,200],[.3,.3,.3],**TR) for s in(-1,1) for y in(14,40)]+[box([-1606,0,z],[3,236,7],RIB,**TR) for z in(125,327)]+[box([-1606,s*78,128],[2,40,5],[.5,.03,.02],**TR) for s in(-1,1)]+[box([-1575,s*98,66],[3,56,62],DARK,**TR) for s in(-1,1)]
P+=[box([-440,0,82],[260,12,12],DARK,**TR),box([-520,-34,88],[130,8,9],DARK,rot=[0,28,0],**TR),box([-520,34,88],[130,8,9],DARK,rot=[0,-28,0],**TR)]
P+=[cyl([x,s*98,50],[100,100,32],[.012,.012,.014],rot=[0,0,90],**TR) for x in(-690,-1330,-1470) for s in(-1,1)]+[cyl([x,s*114.6,50],[52,52,1.6],[.16,.16,.165],rot=[0,0,90],**TR) for x in(-690,-1330,-1470) for s in(-1,1)]
L.append(dict(at=[-1650,0,120],cd=3.2,radius=800,color=[1,.05,.03],**TR))
P+=[box([-4400,s*96,2.2],[5600,34,.8],TRACK,on='drive',off='pickup',**TR) for s in(-1,1)]
RA=dict(on='pickup+6.4',**TR); RX,RY,RZ=460,5,229.4; rf=RX-9.2; P+=[box([RX,RY,RZ],[18,26,11],[.02,.02,.024],**RA),box([rf,RY+5,RZ+1],[.6,9,2.6],[1,.42,.08],glow=1.6,flicker=.2,**RA),sph([rf-.2,RY-7,RZ+1.6],[1.3,1.3,1.3],[1,.12,.04],glow=5,**RA)]+[box([rf,RY+i*1.6,RZ-2.4],[.5,.8,1.8],[.1,.1,.11],**RA) for i in range(-4,5)]   # the radio
seat=157
def joss(a,b,does): return dict(who='joss',at=[393,67,seat],yaw=0,coat=[.24,.07,.02],**TR,**({'from':a,'until':b} if b else {'from':a}),does=does)
C+=[dict(who='player',seat=0,at=[0,0],**TR,**{'from':'drive','until':'pickup'}),
    dict(who='joss',at=[STOPX+1050,265],yaw=196,coat=[.24,.07,.02],**{'from':'pickup','until':'pickup+6.4'},does=[dict(t='pickup-1',move='thumb_out'),dict(t='pickup+4.3',stop=True),dict(t='pickup+4.7',go=[[STOPX+860,300]],speed=105)]),
    joss('pickup+6.4','flags',[dict(t='pickup+4',move='sit_heater'),dict(t='pickup.twice-3.3',move='sit_radio',hold=True)]),
    joss('flags',BO,[dict(t='flags.sing-3.3',ready='flags',move='sit_ask',**{'in':0},hold=True)]),
    joss(BO,None,[dict(t='ring.tove.said+0.6',ready=BO,move='sit_door',**{'in':0},hold=True)]),
    dict(who='player',seat=0,at=[0,0],**TR,**{'from':'crack','until':BO})]
# ---- the crack: a burst, a stop, then under the lens
BLK=dict(color=[.03,.045,.07],glow=.03)      # unlit, so that the headlights do not turn it white
WET=[.2,.25,.29]
def black(at,size,**k): return dict(shape='box',at=at,size=size,**BLK,**k)
def line(id,ax,ay,bx,by,w,t,d,grown=1.6):     # one stretch of it: opens in d seconds, t after the first; a wet edge on one side
    l=math.hypot(bx-ax,by-ay)+w*.5; a=math.degrees(math.atan2(by-ay,bx-ax))
    P.append(grp(id,[ax,ay,0],rot=[0,a,0],on=cs(TC-t),keys=[dict(t=cs(TC-t),scale=[.02,.4,1]),dict(t=cs(TC-t-d),scale=[1,1,1],ease='linear'),dict(t=cs(TC-t-2.2),scale=[1,grown,1])]))
    P.extend([black([l/2,0,2.0],[l,w,1.0],**{'in':id}),box([l/2,w*.5+.35,1.9],[l*.96,.5,1.0],WET,**{'in':id})]); return a
def fork(name,x,y,a,length,w,t,deep):          # runs on in short crooked pieces, each a little thinner, and throws off smaller ones
    n=max(2,int(length/46)); step=length/n
    for i in range(n):
        b=a+rnd.uniform(-30,30); l=step*rnd.uniform(.75,1.25); ex,ey=x+l*math.cos(math.radians(b)),y+l*math.sin(math.radians(b)); ww=w*(1-.75*i/n)
        line('%s_%d'%(name,i),x,y,ex,ey,max(.7,ww),t+.035*i,.05); x,y=ex,ey
        if deep and rnd.random()<.34: fork('%s_%d'%(name+'v',i),x,y,b+rnd.choice((-1,1))*rnd.uniform(32,64),length*rnd.uniform(.25,.5),ww*.6,t+.035*i+.05,deep-1)
x1=CR+190; pts=[(STOP4+560,70)]; n=22
for i in range(1,n+1):
    u=i/n; pts.append((STOP4+560+(x1-STOP4-560)*u+rnd.uniform(-14,14),70*(1-u)+(1 if i%2 else -1)*rnd.uniform(5,30)*(1-.4*u)+7*math.sin(i*1.3)))
half=11
for i in range(n):
    (ax,ay),(bx,by)=pts[i],pts[i+1]; d=.15/half; t=i*d if i<half else .40+(i-half)*d
    a=line('crack%d'%i,ax,ay,bx,by,(6.5-3.6*i/n)*rnd.uniform(.7,1.2),t,d)
    if i%2==1 or i in(4,10,14): fork('branch%d'%i,bx,by,a+(1 if i%4==1 else -1)*rnd.uniform(34,66),rnd.uniform(130,380),3.6-1.8*i/n,t+d,1)
# where the back goes down: the ice lies in plates over black water, and they tip as the weight comes on
BL=[.0015,.003,.006]; ON=dict(on=cs(CUT))
WX,WY=STOP4-820,85
P+=[box([WX,WY,2.6],[1980,1060,1.2],BL,**ON),box([WX-150,WY+40,2.5],[1500,1420,1.2],BL,rot=[0,14,0],**ON),box([WX+60,WY-30,2.4],[1500,1340,1.2],BL,rot=[0,-17,0],**ON)]
P+=[grp('surge',[WX-420,WY,-34],keys=[dict(t=cs(4.0),at=[WX-420,WY,-60],scale=[.6,.6,1]),dict(t=cs(2.7),at=[WX-420,WY,-20],scale=[1,1,1]),dict(t=cs(1.7),at=[WX-420,WY,-38],scale=[1.25,1.35,1]),dict(t=cs(.6),at=[WX-420,WY,-24],scale=[1.3,1.4,1]),dict(t=cs(-1.6),at=[WX-420,WY,-44],scale=[1.4,1.5,1])],**ON),
    sph([0,0,0],[1150,640,92],[.004,.007,.012],**{'in':'surge'})]
xs=[-1010,-640,-250,130,500,880]
for i in range(len(xs)):
    for k,yy in enumerate((-430,-150,130,420)):
        w=370+rnd.uniform(-26,18); h=272+rnd.uniform(-22,14); a=rnd.uniform(-9,9); x=WX+xs[i]+rnd.uniform(-14,14); y=WY+yy+rnd.uniform(-10,10)
        deep=max(0,min(1,(560-xs[i])/900)); id='plate%d%d'%(i,k); t0=4.35-.22*(5-i)*0-.25*i*.6+rnd.uniform(0,.2)
        if k in(1,2): zz=-26-95*deep; pi=(7+6*deep); ro=(1 if k==2 else -1)*(4+8*deep)            # under the wheels: goes down with them
        else: zz=(2+13*deep); pi=rnd.uniform(-5,6)*deep; ro=(-1 if k==0 else 1)*(-(5+13*deep))      # beside it: tips towards the hole
        P.append(grp(id,[x,y,4.2],rot=[0,a,0],keys=[dict(t=cs(t0),at=[x,y,4.2],rot=[0,a,0]),dict(t=cs(t0-1.5),at=[x,y,4.2+zz*.55],rot=[pi*.6,a+2,ro*.6]),dict(t=cs(t0-2.2),at=[x,y,4.2+zz*.5],rot=[pi*.5,a+2,ro*.48]),dict(t=cs(-1.4),at=[x,y+(yy*.05),4.2+zz],rot=[pi,a+4,ro])],**ON))
        P.append(box([0,0,-17],[w,h,34],[.16,.22,.28],**{'in':id})); P.append(box([0,0,.4],[w-4,h-4,1.6],ICE,surface='ice',**{'in':id}))
        P+=[box([0,sg*(h/2-1),-2.5],[w,3.5,9],[.55,.66,.74],**{'in':id}) for sg in(-1,1)]+[box([sg*(w/2-1),0,-2.5],[3.5,h,9],[.55,.66,.74],**{'in':id}) for sg in(-1,1)]      # the broken edge: white, it takes the light
        if rnd.random()<.6 and k in(0,3): P+=[snow([rnd.uniform(-40,40),q,1.4],[rnd.uniform(150,320),rnd.uniform(10,30),3.4],1,rot=[0,13+rnd.uniform(-4,4),0],**{'in':id}) for q in(rnd.uniform(-80,-10),rnd.uniform(10,80))]
L+=[dict(at=[STOP4+80,-260,300],to=[WX-300,WY-60,0],cd=26,radius=1900,cone=30,haze=.2,color=[1,.66,.36],on=cs(CUT),off='ring',flicker=.05),
    dict(at=[WX-500,2100,420],to=[WX+100,-250,0],cd=330,radius=5200,cone=40,haze=.5,color=[.5,.66,1],on=cs(CUT)),      # low, from behind: it runs along the broken edges and over the water
    dict(at=[WX-560,-330,70],cd=1.6,radius=620,color=[1,.06,.03],on=cs(CUT),off='ring')]
# ---- the shore
S=STOP4+7600
P+=[snow([S+700,0,-120],[2600,5200,330],20), snow([S-560,-420,-6],[900,340,62],4), snow([S-250,560,-6],[700,420,70],4), snow([S-280,60,-5],[560,300,24],3)]
base=0
P.append(cyl([S-1780,-30,5],[4.5,4.5,240],[.1,.075,.05],rot=[90,3,0])); P+=[cyl([S-1640,-105,8],[15,15,4],DARK),cyl([S-1640,-105,31],[16,16,4],DARK),sph([S-1640,-105,19],[10,10,15],[1,.6,.24],glow=9)]   # Dale's auger pole, flat on the ice ahead of him
# cook shack on the left of the frame (the camera looks back along -x, so left is +y)
hx,hy=S-640,345
P+=[box([hx-190,hy+10,130],[170,16,270],WOOD), box([hx+95,hy+10,130],[190,16,270],WOOD), box([hx-55,hy+10,246],[110,16,40],WOOD), box([hx-55,hy+330,120],[340,10,240],[1,.55,.22],glow=.8),
    box([hx-280,hy+170,130],[14,330,270],WOOD), box([hx+190,hy+170,130],[14,330,270],WOOD), box([hx-45,hy+160,272],[520,380,14],WOOD,rot=[0,0,6]), snow([hx-45,hy+150,286],[560,420,56],4),
    box([hx-106,hy,112],[9,20,226],[.09,.055,.03]), box([hx-4,hy,112],[9,20,226],[.09,.055,.03]), cyl([hx+150,hy+40,330],[17,17,150],DARK)]
P+=[cyl([S-520,-190,10],[15,15,4],DARK), cyl([S-520,-190,33],[16,16,4],DARK), sph([S-520,-190,21],[10,10,15],[1,.6,.24],glow=9)]
P+=[cyl([S-1050,-330,70],[4,4,150],[.1,.075,.05],rot=[6,0,9]), box([S-1054,-306,128],[2,46,30],RED,rot=[0,14,-6]), cyl([S-900,390,70],[4,4,150],[.1,.075,.05],rot=[-5,0,-7])]
P+=[box([S-2300,1250,90],[260,260,190],DARK), snow([S-2300,1250,188],[300,300,50],3), box([S-2166,1250,105],[4,46,40],[1,.6,.28],glow=1.6)]
# the rest of the camp, where the shore comes round on Joss's side: small lights in the window behind him
P+=[box([STOP4-900,8100,-30],[9000,900,260],DARK,rot=[0,-14,0],on='ring')]
for x,y,z,w,h,gl in((900,7000,120,95,60,3.2),(1500,7200,150,60,60,2.6),(2350,6900,95,34,46,6),(3000,7100,140,110,60,2.8),(-300,7250,110,30,40,6),(-1100,7300,150,80,56,2.4),(-2000,7500,120,30,40,5),(-700,7250,200,130,70,3.2),(-1550,7400,170,60,60,5),(-2700,7650,150,120,70,3)):
    P.append(box([STOP4+x,y,z],[w,14,h],[1,.58,.24],glow=gl,flicker=.12,phase=x*.01,on='ring'))
# the tow truck, nose down through the shore ice
TX,TY=S-1750,-560
K.append(dict(id='tow',v='pickup',at=[TX,TY],yaw=158,paint=[.35,.14,.02],snow=[30,60,70],keys=[dict(t=0,at=[TX,TY,-34],rot=[-25,158,0]),dict(t='ring',at=[TX,TY,-34],rot=[-25,158,0]),dict(t='ring+5.2',at=[TX,TY,-46],rot=[-26.5,158,1.5],ease='linear')],lamps=[dict(tail=1.6,on='ring')]))
P+=[cyl([-150,0,150],[14,14,230],[.03,.03,.035],rot=[42,0,0],**{'in':'tow'}),box([-120,0,112],[60,110,46],[.03,.03,.035],**{'in':'tow'}),sph([-10,0,206],[15,15,12],[1,.5,.08],glow=8,levels=[['ring',.15],['ring+0.5',1],['ring+0.9',.15],['ring+1.5',1],['ring+1.9',.15],['ring+2.5',1],['ring+2.9',.15],['ring+3.5',1],['ring+3.9',.15],['ring+4.5',1],['ring+4.9',.15]],**{'in':'tow'}),
    cyl([TX-190,TY+80,2.4],[430,430,1.6],[.0015,.003,.006]),box([TX-60,TY-190,2],[190,120,26],[.16,.22,.28],rot=[-16,30,8]),box([TX-330,TY+290,2],[210,130,26],[.16,.22,.28],rot=[13,-24,-9])]
L+=[dict(at=[TX+40,TY-20,240],cd=4,radius=900,color=[1,.55,.12],on='ring',levels=[['ring',.1],['ring+0.5',1],['ring+0.9',.1],['ring+1.5',1],['ring+1.9',.1],['ring+2.5',1],['ring+2.9',.1],['ring+3.5',1],['ring+3.9',.1],['ring+4.5',1],['ring+4.9',.1]]),
    dict(at=[S-1640,-105,45],cd=2.4,radius=600,color=[1,.62,.28],flicker=.15,on='ring'),
    dict(at=[456,24,190],cd=1.5,radius=260,color=[1,.62,.34],flicker=.25,on=BO,**TR)]
HX,HY=STOP4+120,130
P+=[cyl([HX,HY,3.4],[1500,1050,1.4],BL,on='ring'),cyl([HX+260,HY+260,3.5],[900,760,1.4],BL,on='ring')]
for i,(x,y,w,h,pi,ya,ro) in enumerate([(700,-330,300,210,14,20,8),(830,120,260,240,-12,-15,10),(640,520,320,220,9,38,-16),(250,640,280,240,-8,10,-18),(-180,640,340,230,6,-20,-14),(330,-420,260,200,8,-30,14),(470,330,150,110,-6,50,7),(120,430,170,120,5,-35,-6)]):
    id='floe%d'%i; P.append(grp(id,[HX+x,HY+y,2],rot=[pi,ya,ro],on='ring',swing=dict(rot=[1.6,0,2.2],every=3.1+.3*i,phase=i*1.3))); P+=[box([0,0,-12],[w,h,34],[.16,.22,.28],**{'in':id}),box([0,0,5.5],[w-4,h-4,1.6],ICE,surface='ice',**{'in':id})]
    if i<6: P+=[snow([rnd.uniform(-20,20),q*h,6.4],[w*rnd.uniform(.5,.8),rnd.uniform(12,34),4],1,rot=[0,rnd.uniform(5,20),0],**{'in':id}) for q in(-.22,.06,.27)]
L+=[dict(at=[STOP4+1100,-1300,700],to=[STOP4+300,60,120],cd=95,radius=3600,cone=30,haze=.2,color=[.45,.6,1],on=TI)]
# water in the footwell: it climbs over the boots while we look

def loop_(rx,ry,n=22,wob=0): return [[round(ry*(1+wob*math.sin(3*k*2*math.pi/n))*math.sin(k*2*math.pi/n),2),round(rx*math.cos(k*2*math.pi/n),2)] for k in range(n+1)]
def bo(d): return 'ring.tove.said%+.2f'%(float(BO[len('ring.tove.said'):])+d)
FEET=[(441,81),(445,53)]      # where the boots stand
P+=[grp('bilge',[430,30,162],rot=[-14.6,0,-11],on=BO,keys=[dict(t=BO,at=[430,30,162]),dict(t=JO,at=[430,30,173.5],ease='linear'),dict(t='ring.end',at=[430,30,177],ease='linear')],**TR),box([0,0,-1],[150,206,2],[.002,.004,.007],surface='ice',**{'in':'bilge'})]
for i,(fx,fy) in enumerate(FEET):
    x,y=fx-430,fy-30          # the edge of the water round the boot, and rings that run out from it
    P.append(dict(id='edge%d'%i,shape='strokes',at=[x-2,y,.25],rot=[90,0,0],lines=[loop_(15,7.4)],wide=.5,thick=.3,color=[.2,.24,.28],**{'in':'bilge'}))
    for j in range(4):
        t0=round(.62*j+.3*i,2); q='rip%d%d'%(i,j)
        P.append(grp(q,[x-1,y,-1.5],on=BO,keys=[dict(t=BO,at=[x-1,y,-1.5],scale=[.9,.9,1]),dict(t=bo(t0+.02),at=[x-1,y,-1.5],scale=[.9,.9,1],ease='linear'),dict(t=bo(t0+.06),at=[x-1,y,.12],scale=[.95,.95,1],ease='linear'),dict(t=bo(t0+1.5),at=[x-1,y,.12],scale=[2.9,2.9,1],ease='linear'),dict(t=bo(t0+1.56),at=[x-1,y,-1.5],scale=[2.9,2.9,1],ease='linear')],**{'in':'bilge'}))
        P.append(dict(shape='strokes',at=[0,0,0],rot=[90,0,0],lines=[loop_(17,10,26,.03)],wide=.26,thick=.12,color=[.075,.09,.11],**{'in':q}))
# a paper cup that has floated up from the floor, and one skin of ice
P+=[grp('cup',[37,30,1.2],rot=[0,28,0],swing=dict(rot=[5,9,14],every=1.5),**{'in':'bilge'}),cyl([0,0,0],[6.6,6.6,9.6],[.62,.6,.55],rot=[90,0,0],**{'in':'cup'}),cyl([.6,0,0],[6.9,6.9,4],[.16,.075,.03],rot=[90,0,0],**{'in':'cup'}),cyl([5,0,0],[7.4,7.4,.8],[.7,.68,.63],rot=[90,0,0],**{'in':'cup'})]
P+=[grp('skin',[-14,44,.3],swing=dict(rot=[1,5,1],every=2.3),**{'in':'bilge'}),box([0,0,0],[17,12,.6],[.13,.17,.2],rot=[0,20,0],**{'in':'skin'}),box([9,5,0],[9,8,.6],[.12,.16,.19],rot=[0,-25,0],**{'in':'skin'})]
L+=[dict(at=[-2300,-2300,900],to=[-500,0,150],cd=190,radius=5200,cone=34,haze=.2,color=[.45,.6,1],on='drive',off='pickup',**TR),
    dict(at=[hx-55,hy+250,205],to=[hx-20,-260,20],cd=170,radius=2300,cone=34,haze=.9,color=[1,.62,.3],shadow=True,on='ring'),
    dict(at=[S-520,-190,40],cd=3,radius=800,color=[1,.62,.28],flicker=.12,on='ring'),
    dict(at=[S+300,-900,700],to=[S-500,0,60],cd=70,radius=3500,cone=36,haze=.2,color=[.45,.6,1],on='ring'),
    dict(at=[STOPX+100,900,800],to=[STOPX+1000,240,60],cd=60,radius=3000,cone=30,haze=.2,color=[.45,.6,1],on='pickup',off='pickup+6.4'),
    dict(at=[STOP4+500,-1500,900],to=[STOP4-150,0,60],cd=150,radius=4200,cone=34,haze=.5,color=[.45,.6,1],on='crack',off='ring'),
    dict(at=[441,26,226],cd=1.1,radius=240,color=[1,.6,.3],on='pickup+6.4',off='crack',**TR)]
R={'from':'ring'}
C+=[dict(who='dale',at=[S-1650,-20],yaw=182,coat=[.55,.17,.02],does=[dict(t='ring-2',move='lie_reach')],**R),
    dict(who='camp_woman',at=[S-470,-105],yaw=176,does=[dict(t='ring-2',move='hug_cold')],**R),
    dict(who='irene',at=[S-648,262],yaw=192,coat=[.17,.05,.07],wears=[dict(shape='cylinder',bone='hand_l',at=[14,0,-4],rot=[90,0,0],size=[25,25,15],color=[.3,.31,.33]),dict(shape='cylinder',bone='hand_r',at=[-18,0,0],rot=[0,0,90],size=[2.6,2.6,34],color=[.3,.31,.33])],does=[dict(t='ring-1.4',move='beat_pot')],**R),
    dict(who='toby',at=[S-836,-600],yaw=88,coat=[.05,.2,.12],wears=[dict(shape='cylinder',bone='hand_l',at=[12,0,-10],rot=[0,0,80],size=[42,42,11],color=[.3,.22,.11])],does=[dict(t='ring+0.3',go=[[S-930,-330],[S-1130,-112]],speed=215)],**R),
    dict(who='mara',at=[S-700,-292],yaw=98,does=[dict(t='ring-1',move='press_chest')],**R),
    dict(who='by_man',at=[S-666,-252],yaw=8,does=[dict(t='ring-1',move='lie_still')],**R)]
SH=[dict(id='drive',lead=2.0,tail=1.2,min=11,talk=[radio('last','iceroad_tove_1'),radio('flagged','iceroad_tove_2',.7)],cams=[{'in':'truck','from':[[-2750,-980,560],[-2250,-860,470]],'look':[[700,190,90],[700,170,100]],'mm':28,'focus':2300,'shake':.1}]),
    dict(id='pickup',lead=6.7,tail=1.3,min=16,talk=[say('thanks','joss','Thank you. I couldn\'t feel my feet.'),say('sister','joss','I\'m going to my sister\'s.',.6),radio('radio1','iceroad_radio_1',.7),radio('radio2','iceroad_radio_2',1.0),say('twice','joss','Why did they say it twice?',.8)],cams=[{'in':'truck','from':[[372,-14,268],[372,-14,268]],'look':[[1200,60,205],[1200,75,205]],'mm':35,'focus':1300,'shake':.16},{'t':'pickup+6.4','in':'truck','from':[[447,-60,272],[443,-59,272]],'look':[[402,70,252],[404,70,253]],'mm':24,'focus':150,'shake':.05},{'t':'pickup.radio1-0.2','in':'truck','from':[[420,-1,241.4],[422,-1,240.8]],'look':[[451,5,229.4],[451,5,229.4]],'mm':26,'focus':33,'shake':.05},{'t':'pickup.radio1.said+0.2','in':'truck','from':[[448,-58,272],[445,-56,272]],'look':[[402,70,262],[404,70,262]],'mm':32,'focus':145,'shake':.05}]),
    dict(id='flags',lead=3.6,tail=1.0,min=11,talk=[say('more','joss','There were more flags than this.'),say('sing','joss','Is it supposed to sing like that?',1.6),say('brother','joss','It does that at my brother\'s. That\'s where I\'m going.',.8)],cams=[{'in':'truck','from':[[352,8,266],[356,8,266]],'look':[[1200,20,215],[1200,20,205]],'mm':32,'focus':1500,'shake':.2},{'t':'flags.sing-1.6','in':'truck','from':[[414,-44,274],[416,-41,274]],'look':[[408,70,264],[408,70,265]],'mm':28,'focus':150,'shake':.14}]),
    dict(id='crack',lead=4.1,tail=1.6,min=11.2,talk=[say('what','joss','What was that?'),say('back','joss','We\'re going backwards.',2.0)],cams=[{'from':[[CR,8,30]],'look':[[CR-700,40,52]],'mm':24,'focus':700},{'t':cs(CUT),'from':[[STOP4+60,-1480,500],[STOP4+40,-1380,450]],'look':[[STOP4-430,60,70],[STOP4-370,60,90]],'mm':24,'focus':1600,'shake':.12}]),
    dict(id='ring',lead=.9,tail=1.5,min=14,talk=[say('rope','toby','I\'ve got a rope!'),say('off','dale','Stay off it! It won\'t hold you!',.2),radio('tove','iceroad_tove_3',.6),say('joss','joss','My door won\'t open. Say something.',2.2)],cams=[{'from':[[S+60,-20,181]],'look':[[S-1200,30,80]],'mm':34,'focus':900},{'t':TI,'from':[[STOP4+1500,1080,150],[STOP4+1440,1040,140]],'look':[[STOP4+230,130,120],[STOP4+230,130,105]],'mm':40,'focus':1500,'shake':.12},{'t':BO,'in':'truck','from':[[458,4,184],[458,5,185]],'look':[[440,64,168],[440,64,171]],'mm':24,'focus':62,'shake':.1},{'t':JO,'in':'truck','from':[[380,-66,274],[384,-62,274]],'look':[[410,74,248],[410,74,250]],'mm':28,'focus':145,'shake':.1}])]
D=dict(note="The acted intro of the Ice Road opening. Format: docs/intro-format.md. Centimetres. One truck, moved on the cuts between four places on the ice (x 0, 30000, 52000 and 90000); it faces x. The shore is at 96100 and its camera looks back along -x at the tilted headlights. Tove, under the ice in her tow truck, is only heard.",
 name='the ice road: a black line across the lights',moves='moves_iceroad.json',origin=[-40000,262000,0],
 people=dict(joss=dict(like='hitcher',crew=True),camp_woman=dict(like='rider4',tint=dict(Top=[.06,.065,.08],Bottom=[.03,.03,.035])),by_man=dict(like='rider1',tint=dict(Top=[.06,.07,.1],Bottom=[.04,.04,.045]))),
 roads=[],rails=[],trees=dict(count=0,seed=1,area=[0,0,1,1],keep=[]),
 shots=SH,cars=K,props=P,lights=L,cast=C,sounds=[],
 weather=[dict(t=0,snow=1,fog=0.04,haze=[.034,.043,.064]),dict(t='pickup',snow=1,fog=0.034,haze=[.034,.043,.064]),dict(t='flags',snow=1,fog=0.046,haze=[.034,.043,.064]),dict(t='crack',snow=1,fog=0.034,haze=[.034,.043,.064]),dict(t='ring',snow=1,fog=0.028,haze=[.034,.043,.064])],
 dry=[{'car':'truck','from':'pickup','until':'crack'},{'car':'truck','from':BO,'until':'ring.end'}],
 fades=[[0,2,1,0],['ring.end-0.5','ring.end',0,1]])
import snd; D['make']=snd.ICE_MAKE; D['sounds']=snd.ICE
dump(D,DATA+'intro_iceroad.json')
