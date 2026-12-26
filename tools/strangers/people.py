"""The strangers. For each: whose body and fitting they borrow (`kin`), the head they start from and what is mixed into it, hair, coat, trousers, boots, hat. Colours are linear, lengths in metres.
Heads: walt_face, m_003, m_004, m_005 (men), f_001, f_003, f_006 (women), all of the pack; a minus means away from that head."""
W_,M3,M4,M5,F1,F3,F6='walt_face',*['%s_nrw_FaceMesh'%k for k in('m_003','m_004','m_005','f_001','f_003','f_006')]
FAIR=((.42,.195,.13),(.56,.32,.235)); PALE=((.46,.24,.18),(.66,.43,.34)); RED=((.44,.17,.115),(.62,.33,.24)); TAN=((.30,.15,.092),(.47,.27,.18)); BROWN=((.17,.080,.046),(.27,.142,.088)); DARK=((.085,.038,.022),(.145,.070,.043))
def tones(a,b): return ((a,b),(tuple(x*1.25 for x in a),tuple(x*1.35 for x in b)),(tuple(x*.8 for x in a),tuple(x*.75 for x in b)),(a,tuple(x*1.1 for x in b)))
GREY=tones((.10,.097,.092),(.52,.50,.47)); WHITE=tones((.20,.195,.19),(.72,.70,.67)); BLACK=tones((.007,.006,.005),(.030,.022,.017)); BROWNH=tones((.028,.016,.009),(.115,.066,.036)); DARKB=tones((.014,.009,.006),(.060,.036,.021)); BLOND=tones((.16,.098,.045),(.46,.33,.18)); GINGER=tones((.12,.042,.014),(.42,.17,.060))
RUBBER=lambda c,h=.20:(c,None,(.03,.03,.03),(.03,.03,.03),h,.0095,.0085)
PEOPLE={
 # about 63, thirty winters on the ice off Port Ansel: yellow oilskin, thick beard
 'fisher':dict(kin='dale',head=W_,skin=RED,
    face=dict(mix={M3:-.6,M5:.3},age=.9,fat=.15,tones=GREY,grey=.35,beard=dict(long=1.25,thick=1.0),brow=(1.7140,.0050),brows=1100,hair=dict(kind='crop',high=.004,under_hat=1.70)),
    coat=dict(hem=.70,room=.031,arm=.025,flare=.055,stiff=1.9,quads=9500,cuff=.95),
    wear=dict(close=.80,base=(.62,.33,.018),pale=(.80,.55,.16),cloth='rubber',collar='stand',high=1.05,hood=1,close_by='flap',n_buttons=6,pockets='patch',puff=.006,lining=(.045,.06,.09),under=(.040,.055,.085),dirt=.55,cuffs=(.03,.045,.07),button=([.35,.34,.31],.9,.35)),
    pants=((.030,.034,.030),(.09,.10,.085)),boots=((.030,.034,.028),None,(.22,.12,.05),(.22,.12,.05),0,.0105,.0085),
    cap=dict(col=(.030,.048,.085),cuff=.060,low=.004,slack=.010)),
 # 19, on her way home from college: ski jacket, striped bobble hat, long hair
 'student':dict(kin='mara',head=F1,skin=FAIR,brown=0,
    face=dict(mix={F3:1.15,M3:-.35},tones=GINGER,brow=(1.7165,.0028),brows=620,hair=dict(kind='long',length=.34,high=.004,curl=.35,under_hat=1.70)),
    coat=dict(hem=.765,room=.040,arm=.031,flare=.03,stiff=1.8,quads=9500,cuff=.95),
    wear=dict(base=(.030,.145,.175),pale=(.10,.29,.32),yoke=(.50,.075,.045),cloth='nylon',quilt=.075,collar='stand',hood=1,close_by='zip',pockets='welt',trim=(.50,.075,.045),pocket_col=(.018,.09,.11),lining=(.05,.05,.055),under=(.50,.45,.36),cuffs=(.02,.02,.022),scarf=dict(col=(.55,.40,.10),stripe=(.36,.10,.05),fat=.9,up=.006),dirt=.25),
    pants=((.034,.052,.095),(.17,.23,.31)),boots=((.20,.11,.050),(.50,.42,.28),(.30,.24,.16),(.30,.24,.16),.052,.0085,.0075),
    cap=dict(col=(.50,.075,.045),bands=((.0,.052,(.030,.145,.175)),(.085,.105,(.60,.53,.40))),slack=.024,tall=.012,bobble=(.60,.53,.40),cuff=.048)),
 # 50, on foot since the truck went into the ditch: brown canvas coat, cap, a beard full of ice
 'trucker':dict(kin='dale',head=M4,skin=RED,
    face=dict(mix={W_:.55,M5:-.5},age=.6,fat=.75,tones=BROWNH,grey=.30,beard=dict(long=1.9,thick=1.15,ice=1),brow=(1.7145,.0048),brows=1000,hair=dict(kind='short',high=.008,under_hat=1.715)),
    coat=dict(hem=.845,room=.036,arm=.029,flare=.02,stiff=1.7,quads=9500,cuff=.94),
    wear=dict(base=(.235,.115,.042),pale=(.42,.25,.12),collar='fleece',close_by='zip',pockets='open',chest=1,lining=(.52,.45,.33),under=(.30,.035,.030),plaid=1,trim=(.235,.115,.042),dirt=.55,cuffs=(.05,.035,.025)),
    pants=((.030,.045,.078),(.15,.20,.27)),boots=((.17,.095,.042),(.05,.045,.035),(.10,.075,.05),(.10,.075,.05),0,.0075,.0075),
    cap=dict(col=(.020,.040,.030),front=(.50,.47,.40),patch=(.16,.085,.035),visor=1,cuff=.012,low=-.012,slack=.012,tall=.003)),
 # 41, on foot since they shut the hospital: wine-red wool coat over pale blue scrubs
 'nurse':dict(kin='mara',head=F3,skin=TAN,brown=1,
    face=dict(mix={F1:.55,F6:.2},age=.30,tones=BLACK,brow=(1.7165,.0030),hair=dict(kind='bun',high=.004,tie=(0,.076,1.590),n=300,length=.05)),
    coat=dict(hem=.61,room=.031,arm=.024,flare=.07,stiff=1.3,quads=10500,cuff=.95),
    wear=dict(base=(.17,.018,.026),pale=(.30,.07,.075),cloth='wool',collar='fold',close_by='buttons',n_buttons=5,pockets='welt',badge=(.72,.74,.74),scarf=dict(col=(.42,.41,.39),fat=.95,up=.004,tails=0),under=(.17,.32,.42),under_ribs=0,button=([.05,.02,.02],0,.35),dirt=.4),
    pants=((.17,.32,.42),(.34,.48,.55)),boots=((.58,.57,.54),(.70,.69,.66),(.55,.54,.50),(.45,.50,.52),0,.0045,.0050)),
 # 58, third grade: two coats, one over the other
 'teacher':dict(kin='irene',head=F6,skin=FAIR,
    face=dict(mix={W_:.42,F3:.15},age=.45,fat=.35,tones=BLOND,grey=.25,brow=(1.7150,.0030),hair=dict(kind='bob',length=.17,high=.009,part=.02)),
    coat=dict(hem=.625,room=.036,arm=.027,flare=.08,stiff=1.3,quads=10500,cuff=.93),
    wear=dict(base=(.40,.235,.105),pale=(.58,.42,.25),cloth='wool',collar='fold',close_by='toggles',pockets='open',layer=dict(col=(.050,.075,.060),length=.115,flare=.05),scarf=dict(col=(.10,.20,.14),stripe=(.55,.43,.12),stripes=9,fat=1.0,up=.004),under=(.45,.12,.10),cord=[.10,.05,.025],dirt=.35),
    pants=((.060,.052,.060),(.14,.13,.14)),pants_top=.62,boots=((.080,.032,.022),None,(.03,.028,.026),(.03,.028,.026),.030,.0090,.0065)),
 # 46, the mail out here: blue-grey uniform parka, bag on the hip
 'mail':dict(kin='player',head=M5,skin=BROWN,brown=1,
    face=dict(mix={M3:-.4,M4:.45,F1:.25},age=.35,tones=BLACK,grey=.12,beard=dict(only='lip',long=.8,thick=1.1),brow=(1.7145,.0044),hair=dict(kind='crop',high=.004,under_hat=1.70)),
    wear=dict(base=(.105,.150,.215),pale=(.24,.30,.37),yoke=(.022,.034,.060),collar='stand',hood=0,close_by='flap',pockets='patch',puff=.007,bands=((.27,.305,(.62,.64,.64)),),arm_bands=((.17,.20,(.62,.64,.64)),),bag=dict(col=(.26,.15,.065)),lining=(.05,.06,.08),under=(.30,.36,.42),under_ribs=0,dirt=.4,cuffs=(.02,.028,.045)),
    pants=((.020,.026,.040),(.07,.085,.11)),boots=((.020,.019,.018),(.02,.02,.02),(.018,.018,.018),(.018,.018,.018),0,.0080,.0080),
    cap=dict(col=(.020,.030,.055),bands=((.018,.034,(.105,.150,.215)),),cuff=.056,slack=.008)),
 # 33, let out of the county jail in what he had on: orange cotton, a thermal shirt, no coat
 'inmate':dict(kin='player',head=M3,skin=TAN,brown=1,
    face=dict(mix={W_:-.35,F6:.30},age=.25,tones=BLACK,beard=dict(long=.42,thick=.75,under=0),brow=(1.7145,.0042),hair=dict(kind='crop',high=.003)),
    coat=dict(hem=.820,room=.021,arm=.017,flare=.015,stiff=.8,quads=9500,cuff=.90),
    wear=dict(base=(.72,.150,.018),pale=(.85,.32,.12),collar='crew',close_by=None,pockets=None,cloth='cloth',under=(.55,.53,.48),dirt=.45,cuffs=(.48,.46,.42),cuff_room=.30,thick=.003),
    pants=((.70,.145,.018),(.82,.30,.11)),boots=((.40,.39,.36),None,(.50,.48,.43),(.50,.48,.43),0,.0045,.0060)),
 # 29, the wedding was to be on Saturday: ivory dress to the ankles, a borrowed shawl
 'bride':dict(kin='mara',head=F1,skin=PALE,
    face=dict(mix={F3:.75,F6:.45},tones=DARKB,brow=(1.7165,.0026),hair=dict(kind='bun',high=.007,tie=(0,.074,1.612),n=380,length=.06,strong=.9)),
    coat=dict(hem=.150,room=.016,arm=.011,flare=.115,stiff=.7,quads=11500,cuff=.95),
    wear=dict(base=(.68,.65,.58),pale=(.80,.78,.73),cloth='nylon',collar='crew',close_by=None,pockets=None,waist=.985,under=(.60,.57,.51),under_ribs=0,scarf=dict(col=(.21,.23,.27),fat=1.35,up=-.012,stripes=3,stripe=(.30,.32,.35)),dirt=.75,cuffs=(.55,.53,.47),cuff_room=.2,thick=.003),
    pants=((.60,.58,.52),(.70,.68,.62)),pants_top=.30,boots=((.62,.60,.55),None,(.50,.48,.44),(.50,.48,.44),0,.0045,.0045)),
 # --- met on the road, from the new events
 # 72, pulls a sled with everything the family sent her off with
 'granny':dict(kin='irene',head=F6,skin=PALE,
    face=dict(mix={F1:-.30,M4:.15},age=1.0,tones=WHITE,brow=(1.7150,.0026),brows=420,hair=dict(kind='bun',high=.004,tie=(0,.072,1.585),n=260,length=.045,under_hat=1.70)),
    coat=dict(hem=.47,room=.032,arm=.024,flare=.08,stiff=1.2,quads=10500,cuff=.93),
    wear=dict(base=(.030,.062,.042),pale=(.085,.14,.10),cloth='wool',collar='fold',close_by='buttons',n_buttons=5,pockets='open',scarf=dict(col=(.46,.10,.085),stripe=(.60,.53,.42),stripes=11,fat=1.25,up=.014,tails=0),under=(.40,.36,.30),dirt=.4),
    pants=((.055,.045,.040),(.13,.11,.10)),pants_top=.60,boots=((.055,.040,.030),None,(.03,.028,.026),(.40,.34,.26),.030,.0100,.0075),
    cap=dict(col=(.52,.47,.38),bands=((.066,.074,(.46,.10,.085)),(.082,.090,(.030,.10,.065))),cuff=.050,low=.010,slack=.020)),
 # 44, sample case in hand: the good overcoat of somebody who sells
 'sales':dict(kin='player',head=M5,skin=FAIR,
    face=dict(mix={M4:.6,W_:-.45},age=.30,tones=BROWNH,brow=(1.7145,.0038),hair=dict(kind='short',high=.011,swept=.6,side=.6)),
    coat=dict(hem=.56,room=.027,arm=.020,flare=.05,stiff=1.2,quads=10500,cuff=.945),
    wear=dict(base=(.055,.052,.050),pale=(.14,.135,.13),cloth='wool',collar='fold',close_by='buttons',n_buttons=4,pockets='welt',scarf=dict(col=(.33,.050,.045),stripe=(.10,.02,.022),fat=.85,up=.004),under=(.55,.56,.58),under_ribs=0,dirt=.35,button=([.04,.035,.03],0,.3)),
    pants=((.045,.044,.048),(.11,.11,.12)),boots=((.030,.016,.010),(.02,.015,.01),(.02,.018,.016),(.02,.018,.016),0,.0050,.0050)),
 # 21, walked away from the roadblock and tore the badges off
 'deserter':dict(kin='toby',head=M5,skin=PALE,
    face=dict(mix={F3:.35,M3:.25},tones=BROWNH,brow=(1.7150,.0034),brows=620,hair=dict(kind='crop',high=.002)),
    coat=dict(hem=.755,room=.033,arm=.026,flare=.03,stiff=1.5,quads=9500,cuff=.945),
    wear=dict(base=(.088,.092,.052),pale=(.19,.195,.12),collar='stand',hood=1,close_by='flap',pockets='patch',puff=.012,chest=1,badge=(.045,.048,.026),lining=(.05,.052,.032),under=(.105,.085,.055),dirt=.6,cuffs=(.04,.042,.026)),
    pants=((.088,.092,.052),(.19,.195,.12)),boots=((.022,.018,.014),(.03,.025,.02),(.02,.018,.016),(.02,.018,.016),0,.0080,.0075),
    cap=dict(col=(.040,.042,.026),cuff=.050,slack=.006)),
 # 61, builds a boat a hundred miles from the sea
 'builder':dict(kin='dale',head=W_,skin=RED,brown=1,
    face=dict(mix={F6:.55,M3:.35},age=.85,tones=GREY,grey=.5,beard=dict(only='lip',long=1.2,thick=1.3),brow=(1.7140,.0052),brows=1200,hair=dict(kind='short',high=.010,receding=.018,swept=.4)),
    coat=dict(hem=.800,room=.031,arm=.026,flare=.03,stiff=1.6,quads=9500,cuff=.94),
    wear=dict(base=(.055,.085,.135),pale=(.20,.26,.33),collar='fold',close_by='buttons',n_buttons=6,pockets='open',chest=1,cloth='cloth',under=(.45,.42,.35),dirt=.9,trim=(.055,.085,.135),button=([.30,.20,.09],.8,.4)),
    pants=((.16,.105,.055),(.32,.24,.15)),boots=((.24,.14,.06),(.10,.07,.04),(.40,.33,.22),(.40,.33,.22),0,.0070,.0075)),
 # 38, came straight from the choir: a red robe down to the boots under a borrowed parka
 'singer':dict(kin='mara',head=F1,skin=DARK,brown=1,
    face=dict(mix={F6:-.35,M5:.15},age=.10,fat=.35,tones=BLACK,brow=(1.7165,.0032),hair=dict(kind='braid',high=.005,tie=(0,.074,1.580),path=((0,.074,1.580),(0,.098,1.545),(.015,.108,1.49),(.03,.112,1.40),(.035,.115,1.33)),turns=6)),
    coat=dict(hem=.735,room=.037,arm=.028,flare=.05,stiff=1.5,quads=9500,cuff=.95),
    wear=dict(base=(.115,.105,.095),pale=(.24,.225,.205),collar='stand',hood='fur',fur=(.34,.31,.27),close_by='flap',pockets='patch',layer=dict(col=(.36,.014,.022),length=.600,flare=.34,folds=.05,rows=26),under=(.55,.54,.50),lining=(.36,.014,.022),dirt=.35),
    pants=((.36,.014,.022),(.5,.05,.05)),pants_top=.45,boots=((.030,.022,.018),(.02,.02,.02),(.02,.018,.016),(.02,.018,.016),0,.0070,.0065)),
 # 48, the last snowplow of the county
 'plow':dict(kin='dale',head=M4,skin=TAN,brown=1,
    face=dict(mix={W_:.35,F6:.40,M3:.35},age=.55,fat=.95,tones=BLACK,grey=.30,beard=dict(long=.55,thick=1.0,only='lip'),brow=(1.7140,.0050),brows=1100,hair=dict(kind='crop',high=.004,under_hat=1.70)),
    coat=dict(hem=.770,room=.038,arm=.030,flare=.03,stiff=1.7,quads=9500,cuff=.945),
    wear=dict(base=(.85,.185,.012),pale=(.95,.40,.14),yoke=(.030,.032,.036),cloth='nylon',collar='stand',hood=1,close_by='zip',pockets='patch',puff=.009,bands=((.255,.310,(.70,.72,.70)),(.095,.145,(.70,.72,.70))),arm_bands=((.20,.25,(.70,.72,.70)),(.36,.41,(.70,.72,.70))),trim=(.030,.032,.036),pocket_col=(.85,.185,.012),lining=(.05,.05,.055),under=(.12,.12,.13),dirt=.6),
    pants=((.030,.032,.036),(.09,.095,.10)),boots=((.16,.095,.045),(.05,.045,.035),(.05,.045,.04),(.05,.045,.04),.050,.0090,.0085),
    cap=dict(col=(.030,.030,.032),bands=((.020,.030,(.85,.185,.012)),),cuff=.054,slack=.010)),
 # --- the eleven newest survivors
 # 62, thirty winters of keeping a ski lodge warm: green work coat with a fleece collar, wool jumper, trousers wet to the knee from the boiler room; white moustache, bare head, glasses
 'gus':dict(kin='dale',head=W_,skin=RED,brown=1,
    face=dict(mix={M3:.30,M5:.35},shape=[('push',(0,-.128,1.6215),(.016,.010,.0045),(0,-.0032,0)),('scale',(0,-.105,1.590),(.030,.030,.018),(.84,1,1)),('push',(.055,-.060,1.600),(.018,.030,.022),(-.0050,0,.0015))],age=1.75,fat=.40,tones=WHITE,grey=.26,beard=dict(only='lip',long=1.25,thick=1.3),brow=(1.7135,.0052),brows=1250,hair=dict(kind='short',high=.007,receding=.030,bald=.020,fine=.72)),
    glasses=dict(col=(.045,.022,.012)),
    coat=dict(hem=.815,room=.034,arm=.028,flare=.03,stiff=1.6,quads=9500,cuff=.94),
    wear=dict(base=(.032,.062,.036),pale=(.10,.15,.095),collar='fleece',soft_collar=1,close_by='zip',pockets='open',chest=1,lining=(.50,.44,.32),under=(.30,.060,.035),trim=(.032,.062,.036),dirt=.30,cuffs=(.20,.045,.030)),
    pants=((.055,.047,.038),(.16,.14,.115)),wet=.47,boots=((.120,.062,.028),(.05,.045,.035),(.10,.075,.05),(.10,.075,.05),.050,.0080,.0080)),
}
