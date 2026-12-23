def t(hz,vol=1,**k): 
    k={('in' if a=='in_' else a):b for a,b in k.items()}; return dict(hz=hz,vol=vol,**k)
def n(seed,vol=1,**k):
    k={('in' if a=='in_' else a):b for a,b in k.items()}; return dict(noise=seed,vol=vol,**k)
def m(length,peak,layers,loop=False): return dict(len=length,peak=peak,**({'loop':True} if loop else {}),layers=layers)
def L(t,ch,s,vol=None): return dict(t=t,loop=ch,sound=s,**({'vol':vol} if vol is not None else {}))
def O(t,s,vol=1): return dict(t=t,once=s,vol=vol)
def triple(f): return sum([f(at) for at in(0,.42,.84)],[])
def knock(at): return [t(196,1,at=at,fade=20,len=.5),t(523,.4,at=at,fade=32,len=.4),t(1140,.12,at=at,fade=45,len=.3),n(3,.25,at=at,low=1400,fade=70,len=.15)]
AVA_MAKE=dict(
 av_murmur=m(7,.2,[n(21,1,low=850,high=260,beat=[2.9,.8]),n(22,.7,low=620,high=180,beat=[2.1,.9]),n(23,.4,low=1500,high=700,beat=[4.3,.95])],True),
 av_hum=m(5,.3,[t(1174,1),t(1181,.8),t(1762,.35),t(587,.5)],True),
 av_clink=m(2.1,.35,[t(f,v,at=a,fade=16,len=.6) for f,v,a in((2790,1,.03),(3340,.7,.21),(2510,.8,.34),(3720,.5,.55),(2790,.8,.68),(3110,.9,.9),(2510,.6,1.13),(3340,.8,1.3),(2950,.7,1.52),(3720,.6,1.77),(2790,.8,1.9))],True),
 av_smash=m(1.1,.6,[n(31,1,high=2200,fade=16),t(3180,.4,fade=9),t(4230,.3,at=.05,fade=12),t(2660,.3,at=.13,fade=11)]),
 av_slide=m(8,.75,[n(41,1,low=110),n(42,.5,low=520,high=90,beat=[.5,.3]),n(43,.16,low=2600,high=700,beat=[1.25,.4]),t(31,.5,beat=[.75,.3])],True),
 av_hit=m(2.6,.95,[t([62,24],1,fade=2.6),n(51,.8,low=260,fade=5),n(52,.35,low=1800,fade=14)]),
 av_crack=m(2.4,1,[n(55,1,fade=34),n(56,.7,low=700,fade=6),t([120,38],.9,fade=3.5),n(57,.35,low=220,at=.2,in_=.1,fade=1.6)]),
 av_thump=m(.5,.6,[t([150,90],1,fade=22),n(58,.5,low=900,fade=40),t(1700,.12,fade=30)]),
 av_breath=m(7.2,.22,[n(61,1,low=780,high=240,beat=[.2778,1]),n(62,.5,low=1900,high=900,beat=[.5556,1])],True),
 av_knock=m(1.7,.5,triple(knock)),
 av_horn=m(2.6,.4,sum([[t(392,1,at=a,len=l,in_=.03,harm=4,low=430),t(466,.8,at=a,len=l,in_=.03,harm=4,low=430)] for a,l in((0,.5),(1.35,.32))],[])),
 av_creak=m(2.4,.4,[t([96,71],1,harm=7,low=480,in_=.3,beat=[17,.7],fade=.9),t([150,118],.4,at=.5,harm=5,low=700,in_=.2,beat=[23,.8],fade=1.4)]))
AVA=[L(0,'wind','wind1',.5),L(0,'bed','idle',.3),L(0,'extra','av_murmur',.55),L(0,'music','m_warm',.35),
 O('steps+2.1','step1',.3),O('steps+2.9','step2',.3),O('steps+3.7','step1',.28),O('steps+4.5','step2',.26),
 L('hum','bed','av_hum',.35),L('hum','extra','av_clink',.12),L('hum','wind','wind1',.25),L('hum','music',''),
 L('hum+2','extra','av_clink',.45),L('hum+2.4','bed','av_hum',.8),O('hum+4.95','av_smash',.6),
 L('hum+5.2','extra',''),L('hum+5.2','bed','av_hum',.4),L('hum+5.2','wind','wind1',.3),L('hum+7.6','extra','av_clink',.25),L('hum+10.5','extra','av_clink',.6),O('hum+6.6','av_creak',.5),
 L('hum.nowind-1.0','wind',''),L('hum.nowind.said+0.1','bed','av_slide',.2),L('hum.shout+0.2','bed','av_slide',.38),L('hum.end-0.6','bed','av_slide',.7),L('white','bed','av_slide',1),L('white+0.1','extra',''),
 O('hum.shout+0.6','av_thump',.6),O('hum.shout+1.0','av_thump',.7),O('hum.shout+1.4','av_thump',.7),O('white+0.1','av_smash',1),O('white+0.14','av_hit',1),O('white+0.4','av_creak',.8),L('white+0.95','bed',''),L('white+0.95','wind',''),
 L('white+2.4','extra','av_breath',.5),L('under','wind','wind1',.3),L('under+0.5','extra','av_breath',.75),
 O('under.table+0.3','step1',.4),O('under.table+1.0','step2',.45),O('under.table+1.7','step1',.45),O('under.table+2.4','step2',.45),O('under.breathe.said+1.2','step1',.4),O('under.breathe.said+1.9','step2',.35),O('under.breathe.said+2.6','step1',.25),
 O('under+10.4','av_creak',.4),O('under.said+0.55','av_knock',.6),
 L('ring','extra',''),L('ring','wind','wind1',.4),O('ring+0.9','av_knock',.75),L('ring+1.0','music','m_still',.5),O('ring+5.3','av_horn',.55),O('ring+10.0','av_knock',1),O('ring+10.3','av_horn',.6),O('ring+11.4','av_creak',.6),L('ring+11.6','bed','av_slide',.12),O('ring.no.said+0.4','av_crack',1),L('ring.no.said+0.44','wind',''),L('ring.no.said+0.44','bed','')]
ICE_MAKE=dict(
 ic_sing=m(8,.4,[t(174,1,beat=[.25,.5]),t(175.2,.8),t(261.5,.4,beat=[.375,.8]),t(523,.12,beat=[.125,.9])],True),
 ic_crack=m(2.2,1,[n(71,1,fade=38),n(72,.7,low=900,fade=7),t([170,52],.7,fade=6),n(73,.25,low=300,at=.25,in_=.1,fade=2)]),
 ic_run=m(2.6,.6,[n(74,1,high=1500,beat=[21,1],fade=.9),n(75,.6,low=1300,high=300,beat=[13,1],fade=.7),t([420,150],.3,fade=1.5)]),
 ic_groan=m(4.2,.6,[t([84,49],1,harm=7,low=420,in_=.7,beat=[9,.45],fade=.35),t([131,92],.45,at=.8,harm=5,low=600,in_=.5,beat=[14,.6],fade=.7),n(76,.3,low=200,in_=1)]),
 ic_water=m(6,.4,[n(77,1,low=480,beat=[1.5,.7]),n(78,.5,low=1500,high=500,beat=[2.6667,.9]),n(79,.6,low=150)],True),
 ic_pot=m(1.4,.45,sum([[t(612,1,at=a,fade=6),t(1487,.6,at=a,fade=9),t(2313,.3,at=a,fade=14),n(80,.4,at=a,high=900,fade=60,len=.1)] for a in(.4,1.1)],[]),True),
 ic_heater=m(5,.3,[n(81,1,low=1100,high=200),t(118,.15,harm=3)],True))
TI,BO,JO='ring.tove-0.5','ring.tove.said-0.6','ring.tove.said+1.5'
ICE=[L(0,'wind','wind2',.55),L(0,'bed','drive',.75),L(0,'extra',''),L(0,'music','m_road',.4),
 L('pickup','wind','wind1',.35),L('pickup','bed','drive',.6),L('pickup+3.4','bed','idle',.6),O('pickup+6.4','door',.6),L('pickup+6.4','extra','ic_heater',.5),L('pickup+6.4','music',''),L('pickup+6.4','wind','wind1',.25),
 O('pickup.radio1-0.2','static',.5),L('pickup.radio1-0.2','extra','radio',.6),L('pickup.radio2.said+0.1','extra','ic_heater',.4),
 L('flags','wind','wind3',.4),L('flags','bed','drive',.7),L('flags','extra','ic_sing',.12),L('flags+4','extra','ic_sing',.35),L('flags.sing-1.6','wind','wind1',.35),L('flags.sing-1.6','extra','ic_sing',.6),
 L('crack','wind','wind2',.4),L('crack','bed','drive',.45),L('crack','extra','ic_sing',.8),L('crack+3.4','bed','idle',.35),L('crack+3.15','extra',''),O('crack+3.2','ic_crack',1),O('crack+3.6','ic_run',.8),
 L('crack+4.95','extra','ic_water',.6),O('crack+4.95','ic_groan',.8),O('crack+8.95','ic_groan',.55),
 L('ring','wind','wind2',.5),L('ring','bed','ic_pot',.8),L('ring','extra','ic_water',.12),L('ring','music','m_still',.5),O('ring+1.3','step1',.25),O('ring+1.9','step2',.25),
 L(TI,'bed','idle',.2),L(TI,'extra','ic_water',.45),O(TI,'ic_groan',.7),L(BO,'bed','idle',.3),L(BO,'extra','ic_water',.75),L(BO,'wind','wind1',.25),O(JO,'ic_groan',.6)]
