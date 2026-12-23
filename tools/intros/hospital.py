import os,sys,math,random
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *
P=[];L=[];C=[]
GREEN=[.13,.19,.155];CREAM=[.36,.38,.34];FLOOR=[.13,.15,.14];DARK=[.012,.014,.016];STEEL=[.3,.32,.33];SNOW=[.8,.84,.92];PRINT=[.46,.51,.6];TREAD=[.2,.23,.29]
def rel(pos,yaw,x,y,z):
    a=math.radians(yaw); return [round(pos[0]+math.cos(a)*y+math.sin(a)*x,1),round(pos[1]+math.sin(a)*y-math.cos(a)*x,1),z]
def wall_x(x0,x1,y,openings=(),h=280,top=215,out=1,low=GREEN,high=CREAM):
    """a wall along x with door openings; out: which way it is thick"""
    s=sorted(openings); cur=x0; yy=y+out*6
    def seg(a,b,z0,z1):
        if z0<112: P.append(box([(a+b)/2,yy,(z0+min(z1,112))/2],[b-a,12,min(z1,112)-z0],low))
        if z1>112: P.append(box([(a+b)/2,yy,(max(z0,112)+z1)/2],[b-a,12,z1-max(z0,112)],high))
    for a,b in s:
        if a>cur: seg(cur,a,0,h)
        P.append(box([(a+b)/2,yy,(top+h)/2],[b-a,12,h-top],high)); cur=b
        for q in(a,b): P.append(box([q,y-out*1,top/2],[8,6,top],[.2,.17,.13]))
        P.append(box([(a+b)/2,y-out*1,top+3],[b-a+8,6,8],[.2,.17,.13]))
    if cur<x1: seg(cur,x1,0,h)
def wall_y(y0,y1,x,out=1,h=280):
    P.append(box([x+out*6,(y0+y1)/2,56],[12,y1-y0,112],GREEN)); P.append(box([x+out*6,(y0+y1)/2,(112+h)/2],[12,y1-y0,h-112],CREAM))
def ceiling(x0,x1,y0,y1,h=280):
    P.append(box([(x0+x1)/2,(y0+y1)/2,h+8],[x1-x0+24,y1-y0+24,8],[.03,.03,.03]))
    nx,ny=int((x1-x0)//61),int((y1-y0)//61)
    P.append(box([x0+31,y0+31,h+2],[58.6,58.6,4],[.42,.43,.4],shade=.14,repeat=[nx,[61,0,0],ny,[0,61,0]]))
def floor(x0,x1,y0,y1): P.append(box([(x0+x1)/2,(y0+y1)/2,-4.6],[x1-x0+24,y1-y0+24,10],FLOOR))
def tube(at,cd,phase,levels=None,flick=0,color=(.8,1,.84),yaw=0,radius=1100,shadow=True,off=None,on=None):
    e={'phase':phase}
    if levels: e['levels']=levels
    if flick: e['flicker']=flick
    if off: e['off']=off
    if on: e['on']=on
    P.append(box([at[0],at[1],at[2]+4],[126,20,5],[.3,.31,.3],rot=[0,yaw,0]))
    P.append(box(at,[118,7,5],list(color),rot=[0,yaw,0],glow=5,**e))
    L.append({'at':[at[0],at[1],at[2]-14],'cd':cd,'radius':radius,'color':list(color),'haze':.5,'shadow':shadow,**e})
kits={
 'bed':[box([0,0,46],[92,196,5],STEEL),box([0,0,55],[88,190,14],[.44,.45,.42]),box([0,99,66],[92,4,60],STEEL),box([0,-99,58],[92,4,44],STEEL),cyl([42,95,20],[4,4,40],STEEL),cyl([-42,95,20],[4,4,40],STEEL),cyl([42,-95,20],[4,4,40],STEEL),cyl([-42,-95,20],[4,4,40],STEEL),box([20,-20,63],[2,150,1.2],[.25,.3,.38]),box([-20,-20,63],[2,150,1.2],[.25,.3,.38])],
 'curtain':[box([0,0,232],[3,190,3],STEEL),box([1.5,-86,132],[2.5,7,190],[.2,.29,.3],shade=.3,repeat=[11,[0,8,0]]),box([-1.5,-82,132],[2.5,7,190],[.14,.21,.22],repeat=[11,[0,8,0]])],
 'cabinet':[box([0,0,38],[46,44,76],[.3,.31,.29]),box([0,-22.5,58],[38,2,18],[.22,.23,.22]),box([0,-22.5,30],[38,2,30],[.22,.23,.22])],
 'chair':[box([0,0,47],[44,44,5],[.03,.035,.05]),box([-22,0,70],[4,44,50],[.03,.035,.05]),cyl([-6,26,30],[60,60,3],[.02,.02,.02],rot=[0,0,90]),cyl([-6,-26,30],[60,60,3],[.02,.02,.02],rot=[0,0,90]),box([0,25,66],[40,4,3],STEEL),box([0,-25,66],[40,4,3],STEEL),cyl([30,16,9],[14,14,4],[.02,.02,.02],rot=[0,0,90]),cyl([30,-16,9],[14,14,4],[.02,.02,.02],rot=[0,0,90]),box([-27,18,92],[14,3,3],[.02,.02,.02]),box([-27,-18,92],[14,3,3],[.02,.02,.02])],
 'stand':[cyl([0,0,96],[2.4,2.4,184],STEEL),box([0,0,6],[52,4,3],STEEL),box([0,0,6],[4,52,3],STEEL),box([0,0,188],[26,1.6,1.6],STEEL)],
 'doors':[box([0,-41,105],[5,78,206],[.17,.2,.2]),box([0,41,105],[5,78,206],[.17,.2,.2]),box([-3,-14,140],[1.5,12,62],[.02,.03,.035]),box([-3,14,140],[1.5,12,62],[.02,.03,.035]),box([-3.2,-41,24],[1.2,70,36],STEEL),box([-3.2,41,24],[1.2,70,36],STEEL)],
}
# ---------------------------------------------------------------- the ward
floor(-500,500,-330,330); ceiling(-500,500,-330,330)
wall_y(-330,330,-500,-1); wall_y(-330,330,500,1)
wall_x(-500,500,-330,[(300,400)],out=-1)
P.append(box([350,-420,140],[300,10,300],DARK)); P+= [box([350,-319,244],[34,10,24],[.3,.31,.29]),cyl([350,-313,244],[19,19,2],[.04,.04,.045],rot=[0,0,90])]
# window wall, behind the heads of the beds: sills, mullions, night outside
for a,b in((-500,-440),(-320,-200),(-80,40),(160,280),(400,500)): P.append(box([(a+b)/2,336,186],[b-a,12,188],CREAM))
P.append(box([0,336,46],[1000,12,92],GREEN)); P.append(box([0,336,272],[1000,12,16],CREAM))
for x in(-380,-140,100,340):
    P.append(box([x,336,178],[4,5,172],STEEL)); P.append(box([x,336,178],[120,5,4],STEEL))
    if x!=-140: P.append({'kit':'bed','at':[x,210,0]})
P+= [box([-140,210,46],[92,196,5],STEEL),box([-140,210,55],[88,190,14],[.44,.45,.42]),box([-140,309,66],[92,4,60],STEEL),box([-140,111,58],[92,4,44],STEEL),
     box([-140,160,64],[94,120,7],[.24,.3,.36]),sph([-150,150,68],[34,110,13],[.24,.3,.36]),sph([-126,140,67],[30,100,12],[.24,.3,.36])]
for x in(-260,-20,220): P.append({'kit':'cabinet','at':[x,300,0]})
P.append({'kit':'curtain','at':[196,232,0],'swing':{'rot':[0,0,.7],'every':5.3}}); P.append({'kit':'curtain','at':[-262,215,0],'swing':{'rot':[0,0,.5],'every':6.1}})
# things dropped in a hurry
P+= [box([60,20,1.2],[21,29,.6],[.6,.6,.57],rot=[0,24,0]),box([-60,-60,1.2],[21,29,.6],[.55,.55,.52],rot=[0,-40,0]),box([-210,-130,1.2],[21,29,.6],[.6,.6,.57],rot=[0,70,0]),box([-30,-190,8],[30,22,14],[.2,.1,.05],rot=[0,30,0])]
RED=[.42,.012,.016]
def wheelchair(p,yaw):
    """Sam's chair and the red blanket over his knees"""
    P.append({'kit':'chair','at':[p[0],p[1],0],'rot':[0,yaw,0]})
    P.append(model('Blanket',[p[0],p[1],0],rot=[0,yaw,0]))
# Sam sits between the beds and the dark door, with their back to it
wheelchair([290,-150],138)
C.append({'who':'sam','at':[290,-150],'yaw':138,'from':'ward','until':'hall','coat':[.03,.045,.06],'does':[{'t':'ceiling','move':'sam_chair','in':0,'hold':True}]})
# the drip
P.append({'kit':'stand','at':[-92,172,0]})
P.append({'shape':'group','id':'bag','at':[-103,172,186],'keys':[{'t':0,'rot':[0,-70,0]},{'t':'ward','rot':[0,150,0],'ease':'linear'},{'t':'hall','rot':[0,190,0]}]})
P.append(model('Drip_Bag',[0,0,0],**{'in':'bag'}))
# the whiteboard and the clock
P+= [box([-190,-327,162],[206,3,104],STEEL),box([-190,-325.4,162],[200,2,98],[.72,.74,.72]),box([-190,-322,108],[120,8,3],STEEL),box([-215,-321,110.5],[12,1.6,1.6],[.02,.03,.12]),box([-168,-321,110.5],[12,1.6,1.6],[.3,.02,.02])]
a,w1=write('ALL PATIENTS',0,0,18.5); b,w2=write('OUT BY 6',0,0,24,seed=9)
MARK=[.01,.012,.05]
P.append({'shape':'strokes','at':[-190-86,-324,176],'rot':[0,90,0],'wide':1.7,'color':MARK,'lines':a})
P.append({'shape':'strokes','at':[-190-66,-324,138],'rot':[0,90,0],'wide':2,'color':MARK,'lines':b})
P.append({'shape':'strokes','at':[-190-70,-324,131],'rot':[0,90,0],'wide':2.2,'color':[.35,.015,.015],'lines':[[[0,0],[40,-1.5],[80,.5],[w2+4,-1]],[[w2,-5],[60,-6.5],[6,-5]]]})
P+= [cyl([-46,-327,182],[38,38,5],[.05,.05,.05],rot=[0,0,90]),cyl([-46,-324.6,182],[34,34,2],[.7,.71,.67],rot=[0,0,90])]
P.append({'shape':'strokes','at':[-46,-323,182],'rot':[0,90,0],'wide':1.5,'color':[.02,.02,.02],'lines':[[[0,0],[-8.6,.8]],[[-1,-.6],[11.3,6.5]]]+[[[round(14*math.sin(i*math.pi/6),1),round(14*math.cos(i*math.pi/6),1)],[round(15.6*math.sin(i*math.pi/6),1),round(15.6*math.cos(i*math.pi/6),1)]] for i in range(12)]})
bad=[["ceiling",1],["ceiling+2.1",1],["ceiling+2.16",.15],["ceiling+2.24",.9],["ceiling+2.3",.3],["ceiling+2.42",1],["ceiling+5.9",1],["ceiling+5.95",.35],["ceiling+6.05",1],["ward+4.0",1],["ward+4.06",.3],["ward+4.16",1]]
tube([-260,120,277],3.2,.4,bad); tube([-180,-160,277],9,4.5,flick=.05); P.append(box([240,0,280],[126,20,5],[.12,.12,.12]))
L+= [{'at':[-140,760,330],'to':[-120,100,40],'cd':300,'radius':1600,'cone':42,'haze':.8,'shadow':True,'color':[.45,.6,1],'off':'hall'},{'at':[300,740,340],'to':[240,-60,40],'cd':420,'radius':1600,'cone':36,'haze':.8,'shadow':True,'color':[.45,.6,1],'off':'hall'}]
for l in L: l.setdefault('off','hall')
# ---------------------------------------------------------------- the corridor
A=-2000; n0=len(L)
floor(-60,1700,A-120,A+120); ceiling(-60,1700,A-120,A+120); wall_y(A-120,A+120,-60,-1); 
wall_x(-60,1700,A-120,[(860,960),(1330,1430)],out=-1); wall_x(-60,560,A+120,[(180,280)],out=1); wall_x(720,1700,A+120,[(1080,1180)],out=1)
P+= [box([640,A+126,46],[160,12,92],GREEN),box([640,A+126,250],[160,12,60],CREAM),box([640,A+126,156],[4,5,130],STEEL),box([600,A+126,214],[72,2,16],[.5,.6,.62]),box([575,A+126,120],[18,2,54],[.5,.6,.62],rot=[0,0,14]),box([706,A+126,112],[20,2,38],[.5,.6,.62],rot=[0,0,-18])]
for x,s in((910,-1),(1380,-1),(230,1),(1130,1)): P.append(box([x,A+s*122,107],[96,4,214],[.17,.2,.2])); P.append(box([x+22,A+s*119,140],[14,1.5,50],[.02,.03,.035],**({'off':'call'} if x==1380 else {})))
for s in(-1,1): P.append(box([300 if s>0 else 400,A+s*115,92],[560 if s>0 else 900,4,9],[.2,.15,.1]))
P.append(box([1718,A,130],[4,220,262],DARK)); P+= [{'kit':'doors','at':[1694,A,0]},box([1694,A-100,140],[12,44,280],CREAM),box([1694,A+100,140],[12,44,280],CREAM),box([1694,A,246],[12,170,72],CREAM)]
# the snow, modelled (tools/rooms/intro_snow.py): the trodden line down the middle, the heap under the window, the wet marks of bare feet
r=random.Random(5)
snow=lambda n,at,**k:{**model(n,at,**k),'mesh':'/Game/Own/Intro_snow/SM_'+n}
P+= [snow('Trail',[184,A-8,.1]),snow('Heap',[640,A+119,.1])]
for i in range(5): P.append(box([584+i*28,A+118,93.5+r.uniform(-1.5,1)],[32,r.uniform(12,17),r.uniform(4,8)],SNOW,rot=[r.uniform(-4,4),r.uniform(-5,5),0],surface='snow_ground',tile=1))
# the bare feet: they come in, along the wall, wet on the lino, to the ward's door
for i in range(9): P.append(snow('Bare_R' if i%2 else 'Bare_L',[78+i*46,A+(62 if i%2 else 45)-i*.8,.2],rot=[0,180+(6 if i%2 else -7),0],on='hall.said+0.4'))
P.append({'kit':'bed','at':[1010,A+66,0],'rot':[0,84,0]}); P.append(box([400,A-70,1.2],[21,29,.6],[.55,.55,.52],rot=[0,24,0]))
kits['bed'][2]['id']='x'; del kits['bed'][2]['id']
hall=[["hall",1],["hall+4",1],["hall+4.08",.2],["hall+4.2",.9],["hall.said-0.6",1],["hall.said-0.5",.15],["hall.said-0.35",.7],["hall.said-0.2",.1]]
tube([470,A,277],7,1.1,[["hall",.55],["hall.said+0.4",.55]],flick=.25,on='hall',off='call')
tube([1130,A,277],8,2.0,hall,flick=.12,on='hall',off='call')
L.append({'at':[640,A+520,330],'to':[610,A-10,20],'cd':170,'radius':1500,'cone':34,'haze':1.6,'shadow':True,'color':[.5,.65,1],'on':'hall','off':'ring'})
br=[["call",1],["call+0.9",1],["call+2.0",.06],["call+3.4",.03],["call+3.7",.35],["call+3.9",.06],["call+4.6",.9],["call.tea.said+0.6",.9],["call.tea.said+0.7",.4]]
am=[["call",0],["call+0.9",0],["call+2.0",1],["call+3.4",.75],["call+3.7",.4],["call+3.9",.7],["call+4.6",0]]
for i,(x,cd) in enumerate(((1130,8),(1540,5))):
    tube([x,A,277],cd,2+i,br,flick=.1,on='call',off='ring')
    P.append(box([x,A,274],[118,8,3],[1,.42,.1],glow=.9,levels=am,on='call',off='ring')); L.append({'at':[x,A,258],'cd':2.2,'radius':900,'color':[1,.45,.14],'haze':.5,'shadow':True,'levels':am,'on':'call','off':'ring'})
# the lamp hangs beside the door, as in the last picture
P+= [box([1443,A-116,206],[14,8,12],STEEL),sph([1443,A-109,206],[9,9,9],[.12,.01,.01],off='call.tea.said+0.7'),sph([1443,A-109,206],[10,10,10],[1,.04,.02],glow=9,on='call.tea.said+0.7')]
L.append({'at':[1430,A-90,208],'cd':9,'radius':900,'color':[1,.07,.04],'haze':1.6,'shadow':True,'on':'call.tea.said+0.7','off':'ring'})
# light under that door and behind its pane (the same door as in the last picture), and somebody's feet coming to stand behind it
P.append(box([1380,A-118.6,2],[88,2,3],[1,.62,.3],glow=3,on='call',off='ring',levels=[['call',.5],['call+0.9',.5],['call+2.0',.1],['call+4.6',.5]]))
P.append(box([1402,A-118.8,140],[14,1.6,50],[1,.6,.28],glow=1.1,on='call',off='ring',levels=[['call',1],['call+0.9',1],['call+2.0',.2],['call+4.6',1]]))
# (a shadow enters the slot at the frame's edge, so each foot grows from nothing there)
for d,x in((-.35,1381),(0,1364)):
    k=lambda t:'call.said%+.2f'%(t+d+1.4)
    P.append(box([1336.3,A-117.2,2],[9,1.6,4],[.01,.01,.01],on='call',off='ring',keys=[{'t':k(-.8),'at':[1336.3,A-117.2,2],'scale':[.02,1,1]},{'t':k(-.6),'at':[1341,A-117.2,2],'scale':[1,1,1],'ease':'linear'},{'t':k(.4),'at':[x,A-117.2,2]}]))
# ---------------------------------------------------------------- five doorways
B=2500
floor(-250,1100,B-160,B+160); ceiling(-250,1100,B-160,B+160)
wall_x(-250,1100,B-160,[(90,190),(370,480),(760,860)],out=-1); wall_x(-250,1100,B+160,[(200,300),(430,540),(900,1000)],out=1)
for y in(B-420,B+420): P.append(box([420,y,140],[1500,10,300],[.05,.055,.055]))
P.append(box([1118,B,130],[4,220,262],DARK)); P+= [{'kit':'doors','at':[1094,B,0]},box([1094,B-122,140],[12,84,280],CREAM),box([1094,B+122,140],[12,84,280],CREAM),box([1094,B,246],[12,170,72],CREAM)]
for x,s,o in((140,-1,0),(480,-1,-62),(300,1,64),(810,-1,0),(950,1,0)):
    if o: P.append(box([x+48*math.cos(math.radians(o)),B+s*166+48*math.sin(math.radians(o)),107],[96,4,212],[.17,.2,.2],rot=[0,o,0]))
    else: P.append(box([x,B+s*163,107],[96,4,212],[.17,.2,.2]))
# the room that rings: its door is shut, there is light under it and behind its pane, and the red lamp beside it, low enough for the picture
P+= [box([163,B-160.4,140],[14,1.6,50],[1,.6,.28],glow=1.1),box([140,B-159.5,1.6],[90,3,2.4],[1,.62,.3],glow=3),box([112,B-159,104],[3,5,14],STEEL),
     box([203,B-156,206],[14,8,12],STEEL),sph([203,B-149,206],[10,10,10],[1,.04,.02],glow=9,flicker=.12,phase=3)]
P.append(box([560,B-155,92],[150,4,9],[.2,.15,.1])); P.append(box([-20,B+155,92],[400,4,9],[.2,.15,.1]))
# the two over the bed. The first picture looks past them at the ceiling; the second has them in it from its cut
C+= [{'who':'toby','at':[-214,126],'yaw':12,'from':'ceiling','until':'ward','coat':[.05,.2,.12],'does':[{'t':'ceiling','move':'toby_bed','in':0,'hold':True}]},
     {'who':'mara','at':[-66,122],'yaw':168,'from':'ceiling','until':'ward','coat':[.12,.14,.15],'does':[{'t':'ceiling.asleep-0.9','ready':'ceiling','move':'mara_bed','hold':True},{'t':'ceiling.what-0.9','move':'mara_down','hold':True}]}]
L.append({'at':[-150,262,120],'cd':1.5,'radius':400,'color':[.62,.75,.95],'haze':0,'on':'ceiling','off':'ward'})
mara=[212,B-118];ay=184;ty=178;my=192;agnes=[262,B+106];irene=[436,B-96];sam=[520,B+60];toby=[640,B-12]
# Mara goes out past Sam while they talk, into the dark doorway. Toby stays by the bed, out of the picture
C.append({'who':'mara','at':[-34,54],'yaw':-60,'from':'ward','until':'ward.left-0.7','coat':[.12,.14,.15],'does':[{'t':'ward','go':[[110,-190],[338,-312],[352,-385]],'speed':118}]})
C.append({'who':'agnes','at':[806,A+52],'yaw':187,'from':'hall','until':'call','coat':[.14,.04,.1],'does':[{'t':'hall','move':'agnes_tracks','in':0,'hold':True},{'t':'hall.shoes+0.5','move':'agnes_up','hold':True}]})
C+= [{'who':'mara','at':mara,'yaw':my,'from':'ring','coat':[.12,.14,.15],'wears':[{'shape':'cylinder','bone':'hand_r','at':[-13,0,0],'rot':[90,0,0],'size':[4.8,4.8,19],'color':[.03,.03,.035]}],'torch':{'cd':14,'pitch':-10,'yaw':16},'does':[{'t':'ring','move':'mara_torch','in':0,'hold':True}]},
 {'who':'agnes','at':agnes,'yaw':ay,'from':'ring','coat':[.14,.04,.1],'does':[{'t':'ring','move':'agnes_ledger','in':0,'hold':True}]},
 {'who':'irene','at':irene,'yaw':230,'from':'ring','coat':[.2,.16,.12],'does':[{'t':'ring','move':'irene_pot','in':0,'hold':True}]},
 {'who':'sam','at':sam,'yaw':160,'from':'ring','coat':[.03,.045,.06],'does':[{'t':'ring','move':'sam_chair','in':0,'hold':True}]},
 {'who':'toby','at':toby,'yaw':ty,'from':'ring','coat':[.05,.2,.12],'does':[{'t':'ring','move':'toby_stand','in':0,'hold':True}]}]
# before the bell: Irene at her burner, seen from the room she stands in front of, the boys behind her
C+= [{'who':'irene','at':irene,'yaw':230,'from':'call+4.75','until':'call.tea.said+0.5','coat':[.2,.16,.12],'does':[{'t':'call+4.75','move':'irene_pot','in':0,'rate':.55,'hold':True}]},
 {'who':'sam','at':sam,'yaw':160,'from':'call+4.75','until':'call.tea.said+0.5','coat':[.03,.045,.06],'does':[{'t':'ring','ready':'call','move':'sam_chair','in':0}]},
 {'who':'toby','at':toby,'yaw':ty,'from':'call+4.75','until':'call.tea.said+0.5','coat':[.05,.2,.12],'does':[{'t':'ring','ready':'call','move':'toby_stand','in':0}]}]
# under the lamp, on her line about the empty room
C.append({'who':'mara','at':[1272,A-14],'yaw':172,'from':'call.nobody-0.35','until':'call.said+0.1','coat':[.12,.14,.15],'does':[{'t':'call.nobody-0.35','move':'mara_empty','in':0,'hold':True}]})
L.append({'at':[1140,A+64,196],'cd':1.6,'radius':420,'color':[.7,.82,1],'haze':0,'on':'call.nobody-0.35','off':'call.said+0.1'})
# what they hold
# (a page is 17 wide and 23 deep, tilted to her eyes, its near edge against her stomach: open it is no wider than she is)
bk=lambda x,up=0:rel(agnes,ay,x,30-up*.5,111+up*.87); tl=30
P+= [box(bk(-4.5),[23,17,1.6],[.5,.48,.4],rot=[tl,ay,0],on='ring'),box(bk(-4.5,-1.6),[24,18,1.4],[.12,.03,.03],rot=[tl,ay,0],on='ring')]
# the other half of the ledger: Agnes shuts it
P.append({'shape':'group','id':'cover','on':'ring','at':bk(4,.8),'rot':[tl,ay,0],'keys':[{'t':'ring+6.2','rot':[tl,ay,0]},{'t':'ring+6.9','rot':[tl,ay,174]}]})
P+= [box([0,-8.5,-1.4],[24,17,1.4],[.12,.03,.03],**{'in':'cover'}),box([0,-8.5,0],[23,16,1.4],[.5,.48,.4],**{'in':'cover'})]
q=rel(irene,230,2,46,0); P+= [box([q[0],q[1],90],[46,64,3],STEEL,rot=[0,230,0]),box([q[0],q[1],40],[44,62,3],STEEL,rot=[0,230,0])]
for sx,sy in((20,28),(20,-28),(-20,28),(-20,-28)): t=rel(q,230,sy,sx,46); P.append(cyl(t,[2.5,2.5,90],STEEL))
f=rel(irene,230,-8,40,0); P+= [cyl([f[0],f[1],95],[9,9,8],[.25,.26,.27]),cyl([f[0],f[1],108.5],[17,17,10],[.32,.33,.34]),sph([f[0],f[1],101],[4,4,6],[1,.55,.16],glow=9,flicker=.3,phase=1)]
for i in range(5): t=rel(irene,230,14+(i%3)*9,50+(i//3)*9,95.5); P.append(cyl(t,[7,7,8],[.6,.58,.52]))
fl=rel(irene,230,-22,34,122); L+= [{'at':fl,'cd':2.6,'levels':[['call+4.75',.36],['ring-0.02',.36],['ring',.75]],'radius':1500,'color':[1,.55,.2],'haze':1.2,'shadow':True,'flicker':.22,'phase':1,'on':'call+4.75'},{'at':[405,B-330,150],'to':[470,B+60,20],'cd':46,'levels':[['call+4.75',.36],['ring-0.02',.36],['ring',1]],'radius':1100,'cone':36,'color':[1,.58,.24],'haze':1.6,'shadow':True,'flicker':.12,'phase':1,'on':'call+4.75'}]
wheelchair(sam,160)
P+= [box([500,B+200,70],[50,44,140],[.32,.33,.32]),box([474,B+200,118],[2,30,22],[.015,.02,.025]),cyl([473,B+190,88],[12,12,4],[.05,.05,.05],rot=[90,0,0]),cyl([473,B+210,88],[12,12,4],[.05,.05,.05],rot=[90,0,0])]
t=rel(toby,ty,-36,33,0); P.append({'kit':'stand','at':t,'rot':[0,45,0]}); P+= [box([t[0],t[1]-10,188],[1.6,24,1.6],STEEL),model('Drip_Bag',[t[0],t[1]-21,187],swing={'rot':[0,8,0],'every':4.1})]
P+= [{'kit':'bed','at':[740,B+104,0],'rot':[0,88,0]},box([330,B-40,1.2],[21,29,.6],[.55,.55,.52],rot=[0,24,0]),box([210,B+20,1.2],[21,29,.6],[.55,.55,.52],rot=[0,-50,0])]
# the bell is near us, over a door on our left; the light it throws is what they turn into. Cold window light behind Agnes and at the far end
L+= [{'at':[172,B-108,226],'cd':3.4,'radius':1300,'color':[1,.07,.04],'haze':1.3,'shadow':True,'flicker':.12,'phase':3,'on':'ring'},{'at':[-70,B-70,214],'cd':6,'radius':1100,'color':[1,.09,.05],'haze':.2,'on':'ring'},{'at':[140,B-140,10],'cd':1.2,'radius':260,'color':[1,.6,.3],'haze':0,'on':'ring'},{'at':[250,B+400,230],'to':[235,B+40,10],'cd':44,'radius':1200,'cone':48,'haze':1.2,'shadow':True,'color':[.45,.6,1],'on':'call+4.75'},
 {'at':[985,B+40,236],'cd':6,'radius':1100,'haze':.9,'shadow':True,'color':[.5,.68,1],'flicker':.12,'phase':5,'stutter':11,'on':'ring'},{'at':[-150,B+60,190],'cd':1.1,'radius':1100,'haze':0,'color':[.5,.65,1],'on':'ring'}]
mk={
 'in_tube':{'len':4,'loop':True,'peak':.22,'layers':[{'hz':100,'harm':8,'low':1800,'vol':1,'beat':[2,.15]},{'noise':3,'low':3000,'high':900,'vol':.12}]},
 'in_drip':{'len':.5,'peak':.35,'layers':[{'hz':[700,1500],'len':.07,'fade':30},{'hz':[1400,1100],'at':.05,'fade':26,'vol':.35}]},
 'in_rings':{'len':1.6,'peak':.2,'layers':[{'hz':3100,'fade':22,'vol':.6},{'hz':3420,'at':.09,'fade':24,'vol':.8},{'hz':2950,'at':.2,'fade':20,'vol':.6},{'hz':3300,'at':.27,'fade':26,'vol':.7},{'hz':3150,'at':.52,'fade':18,'vol':.4},{'noise':8,'low':2600,'high':700,'len':.9,'in':.2,'fade':3,'vol':.35}]},
 'in_cart':{'len':5.2,'peak':.3,'layers':[x for i in range(6) for x in ({'hz':[1750,2050],'at':round(i*.72,2),'len':.24,'in':.05,'vol':round(.8*.72**i,2)},{'hz':[1500,1380],'at':round(i*.72+.34,2),'len':.2,'in':.05,'vol':round(.5*.72**i,2)})]+[{'noise':11,'low':240,'len':4.4,'in':.1,'fade':.9,'beat':[2.8,.5],'vol':.7}]},
 'in_generator':{'len':4,'loop':True,'peak':.5,'layers':[{'hz':37,'harm':5,'low':400,'beat':[9.25,.45]},{'noise':5,'low':170,'vol':.8,'beat':[9.25,.6]}]},
 'in_cough':{'len':2.6,'peak':.6,'layers':[{'noise':21,'low':200,'fade':9,'vol':1},{'hz':[42,30],'harm':4,'fade':7,'vol':.8},{'noise':22,'low':220,'at':.42,'fade':8,'vol':.9},{'hz':[44,28],'harm':4,'at':.42,'fade':6,'vol':.8},{'noise':23,'low':180,'at':1.15,'fade':5,'vol':1},{'hz':[40,55],'harm':4,'at':1.3,'in':.5,'vol':.6}]},
 'in_callbell':{'len':3,'loop':True,'peak':.4,'layers':[x for i in range(3) for x in ({'hz':1318,'harm':3,'at':i*.5,'fade':7},{'hz':1046,'harm':3,'at':i*.5+.22,'fade':6,'vol':.9})]},
}
d={'note':"The acted intro of the Hospital opening. Format: docs/intro-format.md. Three sets inside one building, 9 metres up so that the windows look out on nothing: the ward round y 0 (the player's bed is at x -140, the board on the wall y -330), the corridor at y -2000, and the five doorways at y 2500. Written lengths follow the voice; see the format for the names of times.",
 'name':'the hospital: everybody out by six','moves':'moves_hospital.json','origin':[0,262000,900],
 'people':{'sam':{'like':'rider3','crew':True,'tint':{'Top':[.03,.045,.06],'Bottom':[.06,.06,.07]}},'agnes':{'like':'rider4','crew':True,'tint':{'Top':[.14,.04,.1],'Bottom':[.03,.03,.035]}}},
 'shots':[
  {'id':'ceiling','lead':1.8,'tail':1.2,'min':9,'talk':[{'who':'toby','text':'Is that one dead?','gap':0},{'who':'mara','text':'Asleep. Leave the drip alone.','gap':.5,'id':'asleep'},{'id':'wake','who':'toby','text':'Should we wake them up?','gap':.8},{'id':'what','who':'mara','text':'And tell them what?','gap':.9}],'cams':[{'from':[[-140,222,66],[-139,219,68]],'look':[[-150,150,285],[-140,150,262]],'mm':32,'focus':130,'roll':[4,3]},{'t':'ceiling.asleep-0.3','from':[[-140,220,68]],'look':[[-140,122,153]],'mm':30,'focus':125,'roll':[1.5,1.5]}]},
  {'id':'ward','lead':1.6,'talk':[{'who':'sam','text':"Six o'clock, they told me.",'gap':0},{'id':'left','who':'sam','text':'Nobody gets left behind.','gap':1.3}],'then':[{'line':'hospital_tannoy','gap':1}],'tail':.8,'min':14,'cams':[{'from':[[-140,238,113],[-140,232,115]],'look':[[96,150,82],[130,-30,84]],'mm':30,'focus':420},{'t':'ward.left-0.7','from':[[-140,-36,147]],'look':[[-160,-330,163]],'mm':34,'focus':290},{'t':'ward.said','from':[[-233,60,128]],'look':[[350,-330,132]],'mm':30,'focus':620}]},
  {'id':'hall','lead':2.2,'tail':4.4,'min':14,'talk':[{'who':'agnes','text':'They took the ones on wheels first.','gap':0},{'id':'shoes','who':'toby','text':"Then who's walking about with no shoes on?",'gap':2.2}],'cams':[{'from':[[60,A-6,46],[235,A-6,40]],'look':[[900,A-6,42],[1100,A-6,60]],'mm':24,'focus':560},{'t':'hall.said+0.4','from':[[159,A+9,129]],'look':[[293,A+27,0]],'mm':32,'focus':190}]},
  {'id':'call','lead':4.9,'tail':2.6,'min':11,'talk':[{'who':'mara','text':"Next time it won't come back.",'gap':0},{'id':'tea','who':'irene','text':"Then we'll want tea. I've got a burner.",'gap':.6},{'id':'who','who':'toby','text':"Who's ringing that?",'gap':2.4},{'id':'nobody','who':'mara','text':"Nobody. That room's empty.",'gap':.7}],'cams':[{'from':[[780,A+34,150]],'look':[[1600,A-53,160]],'mm':42,'focus':640},{'t':'call+4.75','from':[[472,B-332,142]],'look':[[472,B-96,130]],'mm':34,'focus':240},{'t':'call.tea.said+0.5','from':[[812,A+36,150]],'look':[[1500,A-66,164]],'mm':42,'focus':640},{'t':'call.nobody-0.35','from':[[1112,A+30,132]],'look':[[1278,A-30,163]],'mm':42,'focus':166},{'t':'call.said+0.1','from':[[1262,A-34,30],[1272,A-42,27]],'look':[[1376,A-118,15],[1378,A-118,15]],'mm':34,'focus':140}]},
  {'id':'ring','lead':.2,'tail':1.6,'min':8.6,'talk':[{'id':'dont','who':'agnes','text':'Nobody answer it.','gap':3.1},{'id':'has','who':'sam','text':'Somebody has to.','gap':.8}],'cams':[{'from':[[-236,B+16,150]],'look':[[420,B-22,114]],'mm':34,'focus':620}]}],
 'kits':kits,'props':P,'lights':L,'cast':C,'make':mk,'after':{'sound':'in_callbell','vol':.4},
 'sounds':[{'t':0,'loop':'wind','sound':'wind1','vol':.35},{'t':0,'loop':'bed','sound':'in_tube','vol':.5},{'t':0,'loop':'extra','sound':''},{'t':0,'loop':'music','sound':'m_still','vol':.4},{'t':.7,'once':'in_drip','vol':.6},{'t':'ceiling+2.1','once':'tick','vol':.4},
  {'t':'ward+0.6','once':'in_rings','vol':.5},{'t':'ward.said+0.2','once':'static','vol':.35},
  {'t':'hall','loop':'wind','sound':'wind2','vol':.6},{'t':'hall','loop':'bed','sound':'in_tube','vol':.3},{'t':'hall+0.8','once':'in_cart','vol':.45},{'t':'hall.said-0.2','loop':'bed','sound':''},{'t':'hall.said-0.2','once':'tick','vol':.5},
  {'t':'call','loop':'wind','sound':'wind1','vol':.4},{'t':'call','loop':'bed','sound':'in_generator','vol':.32},{'t':'call+0.9','once':'in_cough','vol':.5},{'t':'call+3.4','once':'in_cough','vol':.35},{'t':'call.tea.said+0.7','loop':'extra','sound':'in_callbell','vol':.38},
  {'t':'ring','loop':'extra','sound':'in_callbell','vol':.8},{'t':'ring','loop':'bed','sound':'in_generator','vol':.14}],
 'weather':[{'t':0,'snow':.85,'fog':.022},{'t':'ward.said','snow':1,'fog':.03},{'t':'ring','snow':.6,'fog':.03}],
 'dry':[{'box':[-520,-440,-20,520,331,400]},{'box':[-80,A-300,-20,500,A+118,400]},{'box':[800,A-300,-20,1800,A+300,400]},{'box':[-300,B-430,-20,1300,B+430,400]}],
 'fades':[[0,2.2,1,0],['ring.end-0.7','ring.end',0,1]]}
def rnd(v):
    if isinstance(v,float): v=round(v,3); return int(v) if v==int(v) else v
    if isinstance(v,list): return [rnd(x) for x in v]
    if isinstance(v,tuple): return [rnd(x) for x in v]
    if isinstance(v,dict): return {k:rnd(x) for k,x in v.items()}
    return v
dump(rnd(d),ROOT+'/data/intro_hospital.json'); print(len(P),len(L))
