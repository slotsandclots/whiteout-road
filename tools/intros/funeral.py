import os,sys,math,random
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *
P=[];L=[];C=[]
WOOD=[.085,.05,.029];PALE=[.42,.29,.16];PLASTER=[.27,.26,.24];BOARD=[.075,.05,.034];SLATE=[.05,.055,.065];SNOW=[.8,.84,.92];IRON=[.02,.02,.022];BLACK=[.012,.012,.014]
# it starts to move as June shouts; a whole second of it can be seen
def T(o): return 'roof.said%+.2f'%(-.1+o)
def rel(pos,yaw,x,y,z):
    a=math.radians(yaw); return [round(pos[0]+math.cos(a)*y+math.sin(a)*x,1),round(pos[1]+math.sin(a)*y-math.cos(a)*x,1),z]
kits={
 'pew':[box([0,0,45],[40,222,5],WOOD),box([-21,0,72],[5,222,50],WOOD),box([-20,0,98],[9,226,5],[.15,.095,.055]),box([-4,-110,42],[46,5,84],WOOD),box([-4,110,42],[46,5,84],WOOD),box([18,0,22],[3,216,30],[.08,.05,.03])],
 'window':[box([0,0,232],[3,3,246],IRON),box([0,0,170],[3,66,3],IRON),box([0,0,232],[3,66,3],IRON),box([0,0,294],[3,66,3],IRON)],
 'sandwich':[box([0,0,0],[9,9,1.4],[.4,.33,.23]),box([0,0,1.7],[9,9,1.6],[.5,.2,.16]),box([0,0,3.2],[9,9,1.4],[.4,.33,.23])],
}
# ---------------------------------------------------------------- the church: x to the front, the aisle along y 0
P.append(box([0,-321,-4],[1320,19,8],WOOD,shade=.4,repeat=[1,[0,0,0],33,[0,20,0]]))
WX=(-420,-190,40,270)
for s in(-1,1):
    y=s*338
    P.append(box([10,y,52],[1300,16,104],PLASTER)); P.append(box([10,y,390],[1300,16,64],PLASTER))
    e=[-640]+[q for w in WX for q in(w-34,w+34)]+[660]
    if s>0: e=e[:-1]+[414,None,506,660] if False else e
    for a,b in zip(e[::2],e[1::2]): P.append(box([(a+b)/2,y,231],[b-a,16,254],PLASTER))
    for w in WX: P.append({'kit':'window','at':[w,y,0],'rot':[0,90,0]}); P.append(box([w,s*326,102],[78,14,5],[.2,.19,.18]))
    P.append(box([10,s*329,60],[1300,3,112],BOARD,)); P.append(box([-630,s*326.5,60],[2,2,112],[.03,.02,.014],repeat=[54,[24,0,0]]))
P+= [box([660,0,320],[16,700,640],PLASTER),box([-646,0,320],[16,700,640],PLASTER)]
# the side door, right at the front
P+= [box([470,325,108],[96,6,216],[.1,.06,.035]),box([470,322,110],[84,4,206],[.06,.04,.026]),box([470,317,104],[74,3,5],[.2,.2,.2]),box([420,322,110],[7,9,222],WOOD),box([520,322,110],[7,9,222],WOOD),box([470,322,222],[108,9,8],WOOD)]
# the roof: the left side stays, the right side comes down between x -640 and 170
R=33.7; W2=404
P.append(box([-600,-169,533],[102,W2,8],BOARD,rot=[0,0,-R],shade=.35,repeat=[13,[104,0,0]]))
for x in range(-600,661,140): P.append(box([x,-160,522],[14,W2,20],WOOD,rot=[0,0,-R]))
P.append(box([10,0,646],[1310,18,26],WOOD))
for x in range(128,661,104): P.append(box([x,169,533],[102,W2,8],BOARD,rot=[0,0,R],shade=.35))
for x in(110,240,380,520): P.append(box([x,160,522],[14,W2,20],WOOD,rot=[0,0,R]))
for x in(-390,-110,310,590): P.append(box([x,0,428],[16,676,20],WOOD) if x>170 or x<-200 else box([x,-170,428],[16,340,20],WOOD))
rr=random.Random(12)
# what falls: roof boards and slates in sections, then the rafters. They lie where they land for the rest of the intro
for i,(x,t,z,ro) in enumerate(((-580,.10,64,[4,3,9]),(-476,.16,88,[-7,-6,14]),(-372,.04,70,[5,8,6]),(-268,0,84,[-6,-4,17]),(-164,.05,80,[8,7,14]),(-60,.02,62,[-5,-9,17]),(44,.09,40,[2,7,-3]))):
    k=[{'t':T(t),'at':[x,169,533],'rot':[0,0,R]},{'t':T(t+.72),'at':[x+rr.uniform(-6,6),216,z+190],'rot':[ro[0]*.5,ro[1]*.4,R+8],'ease':'fall'},{'t':T(t+1.0),'at':[x+rr.uniform(-9,9),228,z],'rot':ro,'ease':'linear'}]
    P.append({'shape':'group','id':'slab%d'%i,'at':[x,169,533],'rot':[0,0,R],'keys':k})
    P+= [box([0,0,0],[101,300 if i%2 else 330,7],BOARD,**{'in':'slab%d'%i}),box([0,-20,7],[98,250,4],SLATE,**{'in':'slab%d'%i}),box([0,-12,13],[90,220,8],SNOW,surface='snow_ground',tile=2,**{'in':'slab%d'%i}),box([-50.5,0,-3],[3,296,14],WOOD,**{'in':'slab%d'%i})]
for i,(x,t,at,ro) in enumerate(((-530,.02,[-520,150,128],[0,12,24]),(-330,-.06,[-318,166,122],[0,-9,30]),(-210,.0,[-206,190,100],[0,20,16]),(-90,-.04,[-84,232,122],[0,-8,30]),(20,.03,[30,240,78],[0,10,-7]))):
    P.append(box([x,160,518],[16,392,22],WOOD,rot=[0,0,R],keys=[{'t':T(t),'at':[x,160,518],'rot':[0,0,R]},{'t':T(t+.72),'at':[(x+at[0])/2,150,at[2]+120],'rot':[0,ro[1]*.5,ro[2]*.4+14],'ease':'fall'},{'t':T(t+1.0),'at':at,'rot':ro,'ease':'linear'}],off='name')); P.append(model('Rafter_Long',at,rot=ro,on='name'))
P.append(box([-110,168,428],[16,338,20],WOOD,keys=[{'t':T(-.1),'at':[-110,168,428],'rot':[0,0,0]},{'t':T(.85),'at':[-120,214,92],'rot':[0,8,9],'ease':'fall'}]))
# dust that runs ahead of it: a few boards' worth of plaster, let go early
for i in range(9): x=-420+i*62; P.append(box([x,60+rr.uniform(0,170),500],[rr.uniform(5,16),rr.uniform(5,14),4],PLASTER,rot=[20,i*40,10],keys=[{'t':T(-1.0+i*.11),'at':[x,60+rr.uniform(0,170),470]},{'t':T(-.25+i*.11),'at':[x+4,70+rr.uniform(0,150),3],'rot':[190,i*70,40],'ease':'fall'}]))
# powder: two clouds let go along the roof line, three rolling up from where it lands until the black
for x,y,z,w,a,b,up in((-330,150,430,420,-.35,1.0,-190),(-90,170,440,380,-.15,1.0,-200),(-420,150,90,620,.62,1.15,120),(-190,170,80,680,.7,1.15,130),(20,190,70,560,.76,1.15,120)):
    P.append({'shape':'puff','at':[x,y,z],'size':[w,w*.75],'color':[.3,.29,.28],'opacity':.42,'on':'roof','off':'name','keys':[{'t':T(a),'at':[x,y,z],'scale':[.03,.03,.03]},{'t':T(b),'at':[x+60,y-50,z+up],'scale':[1,1,1],'ease':'linear'}]})
# after it: heaps, dropped slates and snow, there from the cut
AFTER={'on':'name'}
for i in range(18):
    x=rr.uniform(-560,110);y=rr.uniform(75,310); P.append(sph([x,y,rr.uniform(0,8)],[rr.uniform(70,150),rr.uniform(60,120),rr.uniform(14,40)],SNOW,surface='snow_ground',tile=2,**AFTER))
for i in range(22):
    x=rr.uniform(-240,200);y=rr.uniform(-44,150); P.append(box([x,y,rr.uniform(2,6)],[rr.uniform(16,40),rr.uniform(12,26),2.5],SLATE,rot=[rr.uniform(-14,14),rr.uniform(0,180),rr.uniform(-12,12)],**AFTER))
for i in range(9):
    x=rr.uniform(-50,150);y=rr.uniform(40,190); P.append(model('Plank_'+'AB'[i%2],[x,y,rr.uniform(5,14)],rot=[rr.uniform(-9,9),rr.uniform(0,360),rr.uniform(-7,7)],**AFTER))
for i in range(11):
    x=-150+i*44; P.append(sph([x,rr.uniform(-46,40),0],[rr.uniform(80,140),rr.uniform(50,90),rr.uniform(4,9)],SNOW,surface='snow_ground',tile=2,**AFTER))
# one rafter came down over the aisle, broken in the middle
P+= [model('Rafter_Half',[92,112,56],rot=[0,174,17],**AFTER),model('Rafter_Stub',[108,-22,18],rot=[4,170,9],**AFTER)]
for i in range(6): P.append(box([rr.uniform(92,106),rr.uniform(28,46),rr.uniform(28,40)],[2.4,rr.uniform(16,30),2],PALE,rot=[rr.uniform(-15,15),rr.uniform(-25,10),rr.uniform(-30,5)],**AFTER))
# the bell rope, beside the altar, from the hole in the ceiling: the last lines are about it
P.append({'shape':'group','id':'rope','at':[598,150,548],'swing':{'rot':[.35,0,.7],'every':3.4}})
P+= [cyl([0,0,-215],[2.6,2.6,430],[.4,.33,.22],**{'in':'rope'}),cyl([0,0,-432],[4.4,4.4,8],[.4,.33,.22],**{'in':'rope'})]+[cyl([0,0,-330-i*13],[5.4,5.4,13],[.3,.03,.04] if i%2==0 else [.45,.42,.36],**{'in':'rope'}) for i in range(5)]
# the pews
for i in range(7): P.append({'kit':'pew','at':[-560+i*100,-186,0]}); P.append({'kit':'pew','at':[-560+i*100,186,0]})
# the coffin on its trestles, flowers, candles, the stove, the reading desk
P+= [box([420,-10,75],[196,56,34],PALE),box([420,-10,93.5],[202,62,5],[.46,.32,.18]),box([420,-10,97],[186,46,3],[.45,.31,.17]),box([420,-10,60],[200,60,4],[.36,.25,.14])]
for x in(360,480): P+= [box([x,-34,29],[6,5,58],WOOD,rot=[0,0,10]),box([x,14,29],[6,5,58],WOOD,rot=[0,0,-10]),box([x,-10,56],[8,66,5],WOOD)]
for x in(350,420,490): P+= [box([x,-39.5,78],[14,2,3],[.45,.36,.16]),box([x,19.5,78],[14,2,3],[.45,.36,.16])]
for i in range(9): P.append(sph([470+rr.uniform(-20,20),-12+rr.uniform(-15,15),102],[8,8,7],[.5,.5,.47] if i%3 else [.3,.03,.05]))
P+= [cyl([436,-238,56],[56,56,84],IRON),cyl([436,-238,100],[64,64,6],IRON),cyl([436,-238,8],[60,60,8],IRON),cyl([436,-238,300],[15,15,400],IRON),box([410,-226,58],[4,25,22],[1,.36,.08],rot=[0,-24,0],glow=5,flicker=.3,phase=2),box([407,-225,58],[3,2,24],IRON,rot=[0,-24,0]),box([407,-225,58],[3,27,2],IRON,rot=[0,-24,0]),cyl([480,-285,16],[34,34,32],[.05,.05,.055])]
P+= [box([610,0,14],[90,420,28],WOOD),box([640,0,82],[30,150,108],[.2,.18,.16]),box([640,0,200],[6,8,110],PALE),box([640,0,222],[6,58,8],PALE)]
for y in(-60,60): P+= [cyl([632,y,146],[4,4,22],[.6,.57,.48]),sph([632,y,160],[2.6,2.6,5],[1,.7,.3],glow=8,flicker=.35,off='roof+0.4')]
# two lamps on long wires. They go out when the power does
for x in(-210,230):
    P+= [cyl([x,0,520],[1.2,1.2,240],IRON),cyl([x,0,392],[34,34,12],IRON),sph([x,0,382],[12,12,14],[1,.72,.4],glow=6,off='roof+0.4'),sph([x,0,382],[12,12,14],[.2,.19,.17],on='roof+0.4')]
    L.append({'at':[x,0,366],'cd':13,'radius':1100,'color':[1,.72,.42],'haze':.4,'shadow':True,'off':'roof+0.4'})
# the windows: grey, then white, one after another, and then the snow is against the glass and no light comes through
order={(1,270):4.2,(1,40):7.2,(1,-190):8.6,(1,-420):9.8,(-1,270):5.4,(-1,40):8.0,(-1,-190):9.2,(-1,-420):10.4}
for (s,w),t in order.items():
    P.append(box([w,s*344,231],[66,3,254],[.8,.88,1],glow=1.6,levels=[['box',.17],['windows+%.1f'%t,.17],['windows+%.1f'%(t+1.5),.62],['windows.end',.6],['roof+0.4',.5],['roof+1.6',.012],['roof.end',.012],['name',.012],['name+0.01',.06]]))
day=lambda a:[['box',a],['windows+4',a],['windows+10',a*.42],['roof',a*.3],['roof+0.4',a*.25],['roof+1.6',0]]
for x,a in((155,1),(-305,1)): L.append({'at':[x+60,820,560],'to':[x-20,20,40],'cd':520,'radius':2200,'cone':34,'haze':1.3,'shadow':True,'color':[.62,.74,1],'levels':day(1),'off':'name'})
L.append({'at':[155,-820,560],'to':[190,0,60],'cd':200,'radius':2200,'cone':34,'haze':.8,'shadow':True,'color':[.62,.74,1],'levels':day(1),'off':'name'})
# the stove, all through: warm, low, from the left
L+= [{'at':[402,-222,62],'cd':10,'radius':900,'color':[1,.45,.14],'haze':.6,'shadow':True,'flicker':.25,'phase':2},{'at':[398,-292,86],'to':[270,20,66],'cd':150,'radius':1500,'cone':52,'color':[1,.5,.19],'haze':.8,'shadow':True,'flicker':.18,'phase':2,'on':'ring'},
 {'at':[404,-214,70],'to':[-60,-20,110],'cd':190,'radius':1500,'cone':50,'color':[1,.5,.19],'haze':.6,'shadow':True,'flicker':.18,'phase':2,'on':'roof','off':'name'}]
# daylight through the hole, once there is one
OPEN=[['roof',0],[T(.12),0],[T(.6),1]]
L+= [{'at':[-190,430,1150],'to':[190,-30,0],'cd':1700,'radius':2600,'cone':30,'haze':.5,'shadow':True,'color':[.66,.78,1],'on':'roof','levels':OPEN+[['name',1],['name+0.01',.6]]},{'at':[-330,330,1100],'to':[20,30,0],'cd':600,'radius':2400,'cone':26,'haze':.4,'shadow':True,'color':[.6,.73,1],'on':'roof','levels':OPEN}]
L.append({'at':[60,120,470],'cd':13,'radius':1500,'color':[.5,.66,1],'haze':0,'on':'roof','levels':[['roof',0],[T(.12),0],[T(.6),.5],['name',1]]})
# after the fall: the stove on Conrad's face, and a storm lantern somebody has hung up by the side door, for June
L.append({'at':[404,-200,96],'to':[326,66,160],'cd':62,'radius':700,'cone':34,'color':[1,.55,.24],'haze':.4,'shadow':True,'flicker':.18,'phase':2,'on':'name','off':'ring'})
P+= [cyl([556,309,170],[11,11,3],IRON,on='ring'),cyl([556,309,148],[12,12,4],IRON,on='ring'),cyl([556,309,159],[7,7,17],[1,.62,.25],glow=3,flicker=.2,phase=4,on='ring'),box([556,317,176],[3,16,3],IRON,on='ring')]
L.append({'at':[553,300,159],'cd':4.5,'radius':700,'color':[1,.6,.27],'haze':.5,'shadow':True,'flicker':.2,'phase':4,'on':'ring'})
# ---------------------------------------------------------------- who is there
def pew(who,row,y,i,mirror=False):
    at=[-60+row*100-4,y]; late=[4.9,6.2,5.5,7.1,4.3,5.1,6.6,4.7,7.6,5.9][i]
    look={'t':'windows+%.1f'%late,'ready':'box','move':'pew_window','rate':round(.85+.05*(i%5),2),'hold':True}
    C.append({'who':who,'at':at,'yaw':round(rr.uniform(-5,5)),'from':'box','until':'roof','does':[look],'coat':[.02,.02,.024]})
    C.append({'who':who,'at':at,'yaw':0,'from':'roof','until':'name.end','does':[{'t':T(-1.75-.23*(i*3%5)),'ready':'roof','move':'pew_roof','rate':round(.95+.04*(i%5),2),'hold':True}],'coat':[.02,.02,.024]})
    # those under the beams are still there afterwards. The families by the doors are not
    if y>0: C.append({'who':who,'at':at,'yaw':0,'from':'ring','does':[{'t':'roof','move':'pew_roof','in':0,'hold':True}],'coat':[.02,.02,.024]})
who=['m_man','m_woman','m_old','m_man2','m_man','m_girl','m_man2','m_woman','m_old','m_man']
for i,(row,y) in enumerate(((-1,-96),(0,-104),(0,-166),(1,-150),(1,-214),(-1,98),(0,106),(0,170),(1,214),(1,158))): pew(who[i],row,y,i)
# the family in the front row, on the aisle: the brother on the left, his daughter on the right
C+= [{'who':'conrad','at':[36,-92],'yaw':0,'from':'box','until':'roof','does':[{'t':'box.keep-0.8','ready':'box','move':'conrad_half','hold':True},{'t':'windows+7.9','move':'pew_window','hold':True}]},
     {'who':'june','at':[36,98],'yaw':0,'from':'box','until':'roof','does':[{'t':'box.came-1','ready':'box','move':'june_glance','hold':True},{'t':'windows+4.4','move':'pew_window','rate':1.15,'hold':True}]},
     {'who':'conrad','at':[36,-92],'yaw':0,'from':'roof','until':'name','does':[{'t':T(-1.6),'ready':'roof','move':'pew_roof','hold':True}]},
     {'who':'june','at':[36,98],'yaw':0,'from':'roof','until':'name','does':[{'t':T(-1.7),'ready':'roof','move':'june_up'},{'t':T(-.55),'go':[[210,170],[440,262]],'speed':270}]},
     {'who':'vivian','at':[-564,-112],'yaw':0,'from':'box','until':'roof','does':[{'t':'windows+6.3','ready':'box','move':'pew_window','hold':True}],'coat':[.16,.15,.14]},
     {'who':'vivian','at':[-564,-112],'yaw':0,'from':'roof','until':'name','does':[{'t':T(-1.3),'ready':'roof','move':'pew_roof','hold':True}],'coat':[.16,.15,.14]}]
em=[548,-14]
C+= [{'who':'emil','wears':[{'shape':'sphere','bone':'neck_01','at':[4.5,0,0],'size':[4,13.5,13.5],'color':[.6,.6,.57]}],'at':em,'yaw':180,'from':'box','until':'roof','does':[{'t':'box','move':'priest_read','in':0,'hold':True}]}] # in 'roof' he and the coffin are behind the camera
b=rel(em,180,0,35,113); P+= [box([b[0],b[1]-7,b[2]],[20,14,2],[.55,.53,.46],rot=[14,180,6],off='roof'),box([b[0],b[1]+7,b[2]],[20,14,2],[.55,.53,.46],rot=[14,180,-6],off='roof'),box([b[0],b[1],b[2]-2],[21,30,1.4],[.02,.02,.02],rot=[14,180,0],off='roof')]
# after the fall. Your brother, through the dust
C+= [{'who':'conrad','at':[418,256],'yaw':80,'from':'name','until':'name.end','unsteady':.75,'does':[{'t':'name.where-3.1','go':[[372,112],[326,66]],'speed':110},{'t':'name.where-0.2','move':'call_out','in':.4},{'t':'name.dare-0.9','move':'conrad_sees','in':.5,'hold':True}]},
     {'who':'june','at':[470,262],'yaw':90,'from':'name','until':'name.end','does':[{'t':'name','move':'june_door','in':0,'hold':True}]},
     {'who':'emil','wears':[{'shape':'sphere','bone':'neck_01','at':[4.5,0,0],'size':[4,13.5,13.5],'color':[.6,.6,.57]}],'at':[440,-130],'yaw':200,'from':'name','until':'name.end','unsteady':1}]
RING='ring'
emil=[196,-52];ey=52; vic=[236,-20]; 
C+= [{'who':'conrad','at':[424,62],'yaw':-90,'from':RING,'does':[{'t':RING,'move':'conrad_lid','in':0,'rate':.94,'hold':True}],'coat':[.05,.05,.055]},
     {'who':'june','at':[470,268],'yaw':90,'from':RING,'does':[{'t':RING,'move':'june_door','in':0,'rate':.94,'hold':True}],'coat':[.02,.02,.022]},
     {'who':'emil','wears':[{'shape':'sphere','bone':'neck_01','at':[4.5,0,0],'size':[4,13.5,13.5],'color':[.6,.6,.57]}],'at':emil,'yaw':ey,'from':RING,'does':[{'t':RING,'move':'emil_tie','in':0,'rate':.94,'hold':True}],'coat':[.015,.015,.017]},
     {'who':'m_hurt','at':[248,-22,1],'yaw':196,'from':RING,'does':[{'t':RING,'move':'lie_hurt','in':0,'rate':.94,'hold':True}],'wears':[{'shape':'sphere','bone':'thigh_r','at':[21,0,0],'size':[13,22,22],'color':[.2,.02,.34]}],'coat':[.06,.055,.05]},
     {'who':'m_hurt','at':[248,-22,1],'yaw':196,'from':'name','until':'name.end','does':[{'t':'name','move':'lie_hurt','in':0,'rate':.5,'hold':True}],'wears':[{'shape':'sphere','bone':'thigh_r','at':[21,0,0],'size':[13,22,22],'color':[.2,.02,.02]}],'coat':[.06,.055,.05]},
     {'who':'vivian','at':[282,-136],'yaw':24,'from':RING,'does':[{'t':RING,'move':'vivian_case','in':0,'rate':.94,'hold':True}],'coat':[.16,.15,.14]},
     {'who':'irene','at':[256,98],'yaw':205,'from':RING,'does':[{'t':RING,'move':'irene_tray','in':0,'rate':.94,'hold':True}],'coat':[.05,.04,.05]}]
q=rel([282,-136],24,0,28,104); P.append(model('Case',q,rot=[0,24,0],on=RING))
P.append(model('Tray',rel([256,98],205,3,40,101.5),rot=[-9,205,0],on=RING))
for i in range(6): P.append({'kit':'sandwich','at':[rr.uniform(170,240),rr.uniform(70,130),2],'rot':[rr.uniform(-20,20),i*50,8],'on':'name'})
# the ends of the stole, across the stranger's leg
PUR=[.2,.02,.34]
knot=rel(emil,ey,0,33,39)
for sx in(-1,1):
    k=[]
    for t,(hx,hy,hz) in ((0,(7,18,38)),(.6,(7,18,38)),(1.1,(19,14,48)),(1.9,(18,14,47)),(2.4,(7,18,38)),(2.9,(7,18,38)),(3.4,(20,13,50))):
        h=rel(emil,ey,sx*hx,hy,hz); v=[h[n]-knot[n] for n in range(3)]; l=math.sqrt(sum(c*c for c in v))
        k.append({'t':RING+'+%.2f'%(t/.94),'at':[(h[n]+knot[n])/2 for n in range(3)],'rot':[0,math.degrees(math.atan2(-v[0],v[1])),-math.degrees(math.asin(v[2]/l))],'scale':[1,l/20,1]})
    P.append(box(k[0]['at'],[4,20,1.4],PUR,keys=k,on=RING))
P.append(sph(knot,[7,7,5],PUR,on=RING))
# Vivian's case on their knees, in the back pew
P.append(model('Case',[-530,-112,76],rot=[90,0,0],off='name'))
make={
 'in_wood':{'len':1.7,'peak':.4,'layers':[{'hz':[210,150],'harm':6,'low':900,'in':.25,'fade':2.2,'beat':[23,.7]},{'hz':[330,240],'harm':4,'low':1200,'at':.7,'in':.1,'fade':4,'beat':[31,.8],'vol':.6}]},
 'in_breath':{'len':1.9,'peak':.5,'layers':[{'noise':31,'low':420,'high':60,'in':1.5,'len':1.8,'vol':1},{'hz':[46,31],'harm':3,'in':1.2,'len':1.85,'vol':.6}]},
 'in_roof':{'len':3.4,'peak':1,'layers':[{'noise':41,'low':260,'in':.02,'fade':1.5,'vol':1},{'noise':42,'low':1500,'high':200,'fade':3.4,'vol':.7},{'hz':[52,27],'harm':3,'fade':2.2,'vol':.9}]+[{'noise':50+i,'low':[700,500,900,420,650,380][i],'at':[.09,.2,.34,.52,.83,1.25][i],'fade':[9,8,11,7,9,6][i],'vol':[.9,.8,.7,.8,.5,.45][i]} for i in range(6)]},
 'in_ears':{'len':4,'loop':True,'peak':.16,'layers':[{'hz':3150,'vol':1},{'hz':3162,'vol':.6},{'noise':61,'low':180,'vol':.5}]},
 'in_fists':{'len':1.1,'peak':.5,'layers':[{'noise':101+i,'low':[210,260,190,240][i],'at':[0,.21,.47,.66][i],'fade':17,'vol':[1,.7,.9,.8][i]} for i in range(4)]+[{'hz':[88,60],'harm':3,'at':a,'fade':20,'vol':.6} for a in(0,.21,.47,.66)]},
 'in_toll':{'len':5.5,'peak':.5,'layers':[{'hz':196,'fade':.7},{'hz':392.8,'fade':1.0,'vol':.7},{'hz':466,'fade':1.2,'vol':.55},{'hz':588,'fade':1.7,'vol':.4},{'hz':1046,'fade':3,'vol':.3},{'noise':81,'low':2500,'high':500,'fade':40,'vol':.4}]},
 'in_crumble':{'len':2.4,'peak':.25,'layers':[{'noise':90+i,'low':[2200,1500,2600,1200,1900][i],'high':300,'at':[0,.28,.5,1.0,1.55][i],'fade':[18,14,22,12,20][i],'vol':[.8,.6,.5,.7,.35][i]} for i in range(5)]},
}
d={'note':"The acted intro of the Funeral opening. Format: docs/intro-format.md. One set: the church, x towards the coffin and the altar, the aisle along y 0, the pews in rows from x -560 to 40. The right half of the roof between x -640 and 190 is made of loose sections that fall as June shouts, and lie where they land.",
 'name':'the funeral: the roof takes a breath','moves':'moves_funeral.json','origin':[0,262000,4],
 'people':{'conrad':{'like':'rider1','crew':True,'tint':{'Top':[.035,.036,.04],'Bottom':[.025,.025,.028]}},'june':{'like':'rider2','crew':True,'tint':{'Top':[.014,.014,.017],'Bottom':[.014,.014,.016]}},'emil':{'like':'rider3','crew':True,'tint':{'Top':[.012,.012,.013],'Bottom':[.012,.012,.013]}},
  'm_hurt':{'like':'player_plain','tint':{'Top':[.075,.05,.03],'Bottom':[.03,.03,.035]}},'m_man':{'like':'player_plain','tint':{'Top':[.016,.016,.02],'Bottom':[.014,.014,.016]}},'m_man2':{'like':'rider3','tint':{'Top':[.03,.028,.026],'Bottom':[.022,.022,.025]}},'m_old':{'like':'rider1','tint':{'Top':[.02,.02,.022],'Bottom':[.016,.016,.018]}},'m_woman':{'like':'rider4','tint':{'Top':[.016,.013,.016],'Bottom':[.014,.014,.016]}},'m_girl':{'like':'rider4','tint':{'Top':[.02,.02,.03],'Bottom':[.014,.014,.016]}}},
 'shots':[
  {'id':'box','lead':1.6,'talk':[{'line':'funeral_priest_1','gap':0},{'id':'came','who':'june','text':'They came, Dad. For Grandad.','gap':1.2},{'who':'conrad','text':'I saw.','gap':.6},{'who':'june','text':'Are you going to say hello?','gap':.6},{'id':'keep','who':'conrad','text':"Nine years. It'll keep.",'gap':1.1}],'tail':1.2,'min':11,'cams':[{'from':[[-330,2,124],[-268,2,122]],'look':[[430,-6,92],[430,-6,94]],'mm':40,'focus':720},{'t':'box.keep-1.1','from':[[168,-8,128]],'look':[[36,-84,119]],'mm':42,'focus':155}]},
  {'id':'windows','lead':1.6,'talk':[{'line':'funeral_priest_2','gap':0},{'id':'win','who':'june','text':'Dad. Look at the windows.','gap':1.6},{'who':'conrad','text':"It's only snow.",'gap':.7},{'id':'light','who':'june','text':"Then why can't I see out?",'gap':.9}],'tail':1.2,'min':11,'cams':[{'from':[[-256,-58,152]],'look':[[153,320,169]],'mm':36,'focus':330},{'t':'windows.win-0.6','from':[[186,232,127]],'look':[[-6,-37,112]],'mm':40,'focus':210}]},
  {'id':'roof','lead':1.3,'talk':[{'line':'funeral_priest_3','gap':0},{'id':'up','who':'june','text':'Get up. Dad, get up!','gap':1.5}],'tail':1.35,'min':6,'cams':[{'from':[[352,-52,150],[336,-50,150]],'look':[[-200,40,176],[-200,54,222]],'mm':24,'focus':420},{'t':T(0),'from':[[336,-50,150],[336,-50,146]],'look':[[-200,54,222],[-200,60,206]],'mm':24,'focus':420,'shake':1.6}]},
  {'id':'name','lead':1,'talk':[{'id':'door','who':'june','text':"Dad, open it! They're still coming!",'gap':0},{'id':'no','who':'conrad','text':'No. Stay with me.','gap':.3},{'id':'where','who':'conrad','text':'Where are you? Answer me!','gap':3.4},{'id':'dare','who':'conrad','text':"Nine years. Don't you dare.",'gap':1.7}],'tail':1.8,'min':10,'cams':[{'from':[[170,-46,122]],'look':[[-260,200,400],[-300,180,170]],'mm':20,'focus':420,'roll':[3,3]},{'t':'name.where-0.7','from':[[-96,-34,30],[-92,-34,34]],'look':[[340,112,146],[272,30,102]],'mm':28,'focus':240,'roll':[11,5]}]},
  {'id':'ring','lead':.5,'talk':[{'who':'emil','text':"Hold still. I've done this before.",'gap':0},{'id':'rope','who':'june','text':"There's nobody on the rope.",'gap':2.7},{'id':'tower','who':'conrad','text':"No. That's the tower moving.",'gap':.6}],'tail':.9,'min':9,'cams':[{'from':[[-74,-18,84],[-60,-18,94]],'look':[[330,14,98],[330,14,98]],'mm':24,'focus':340,'roll':[2.5,0]},{'t':'ring.rope-0.35','from':[[630,78,157]],'look':[[492,248,153]],'mm':42,'focus':248},{'t':'ring.tower-0.25','from':[[-60,-18,94]],'look':[[330,14,98]],'mm':24,'focus':340}]}],
 'kits':kits,'props':P,'lights':L,'cast':C,'make':make,
 'sounds':[{'t':0,'loop':'wind','sound':'wind1','vol':.5},{'t':0,'loop':'bed','sound':'fire','vol':.35},{'t':0,'loop':'extra','sound':''},{'t':0,'loop':'music','sound':'m_still','vol':.35},{'t':'box+3.4','once':'in_wood','vol':.3},
  {'t':'windows','loop':'wind','sound':'wind2','vol':.75},{'t':'windows+5','loop':'wind','sound':'wind3','vol':.9},{'t':'windows+6.2','once':'in_wood','vol':.5},
  {'t':'roof+0.4','once':'in_breaker','vol':.55},{'t':'roof+0.4','loop':'music','sound':''},{'t':'roof+0.8','loop':'wind','sound':'wind1','vol':.25},{'t':'roof+1.4','loop':'bed','sound':'fire','vol':.22},{'t':T(-3.4),'once':'in_breath','vol':.75},{'t':T(-.5),'once':'in_wood','vol':.7},{'t':T(.35),'once':'in_roof','vol':1},{'t':T(.95),'once':'in_roof','vol':.8},
  {'t':'name','loop':'extra','sound':'in_ears','vol':.6},{'t':'name','loop':'wind','sound':'wind2','vol':.35},{'t':'name+0.3','once':'in_fists','vol':.7},{'t':'name+1.7','once':'in_fists','vol':.8},{'t':'name.door.said-0.9','once':'in_fists','vol':.9},{'t':'name+2.2','once':'in_crumble','vol':.4},{'t':'name.dare-1','loop':'extra','sound':''},
  {'t':'ring','loop':'wind','sound':'wind2','vol':.7},{'t':'ring','loop':'bed','sound':'fire','vol':.25},{'t':'ring+1.6','once':'in_crumble','vol':.4},{'t':'ring+4.6','once':'in_toll','vol':.8},{'t':'ring+6.6','once':'in_crumble','vol':.5}],
 'weather':[{'t':0,'snow':.7,'fog':.02},{'t':'windows+5','snow':1,'fog':.024},{'t':T(.75),'snow':1,'fog':.11},{'t':'name.no','snow':.95,'fog':.036},{'t':'ring','snow':.8,'fog':.022}],
 'dry':[{'box':[-654,-346,-20,668,346,680],'until':'name'},{'box':[-654,-346,-20,668,-30,680],'from':'name'},{'box':[190,-31,-20,668,346,680],'from':'name'}],
 'fades':[[0,2,1,0],[T(1.0),T(1.06),0,1],['name','name.door.said-0.2',1,1],['name.door.said-0.2','name.no.said+0.6',1,0],['ring.end-0.7','ring.end',0,1]]}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hospital.py')).read().split('def rnd(v):')[1].join(['def rnd(v):','']).split('\ndump(')[0])
dump(rnd(d),ROOT+'/data/intro_funeral.json'); print(len(P),len(L),len(C))
