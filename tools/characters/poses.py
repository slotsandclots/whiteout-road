from walt import *
from PIL import Image
P0={'upperarm_l':((0,1,0),30),'upperarm_r':((0,1,0),-30)}
PO={'walk':{**P0,'thigh_l':((1,0,0),-28),'calf_l':((1,0,0),12),'thigh_r':((1,0,0),18),'calf_r':((1,0,0),30)},
 'sit':{**P0,'thigh_l':((1,0,0),-82),'thigh_r':((1,0,0),-82),'calf_l':((1,0,0),80),'calf_r':((1,0,0),80),'lowerarm_l':((1,0,0),-58),'lowerarm_r':((1,0,0),-58)},
 'crouch':{'upperarm_l':((1,0,0),-40),'upperarm_r':((1,0,0),-40),'spine_02':((1,0,0),18),'thigh_l':((1,0,0),-100),'thigh_r':((1,0,0),-70),'calf_l':((1,0,0),115),'calf_r':((1,0,0),105),'lowerarm_l':((1,0,0),-45),'lowerarm_r':((1,0,0),-45),'foot_r':((1,0,0),-30)},
 'reach':{'upperarm_l':((0,1,0),-25),'upperarm_r':((0,1,0),-30),'lowerarm_l':((1,0,0),-50),'spine_03':((0,0,1),20)}}
im=[]
for k in sys.argv[1].split(','):
    reset(); assemble(pose(PO[k]),['jacket','jackettrim','hat','boots','pants','belt']); studio(); z=.85 if k in('walk','reach') else .95
    shot(OUT+'p_%s.jpg'%k,(0,-.05,z+.05),4,40,4,58,(560,800),10); im.append(Image.open(OUT+'p_%s.jpg'%k))
O=Image.new('RGB',(560*len(im),800)); [O.paste(i,(560*n,0)) for n,i in enumerate(im)]; O.save(OUT+'poses.jpg')
