"""how far sleeves bend in a seated pose"""
import walt,toby; from toby import *
toby.NAMES[:]=['jacket','jackettrim','pants','boots','hat']; im=[]
for a,u in((58,0),(90,0),(115,0),(130,0),(90,40)):
    reset(); q={**POSES['sit'],'lowerarm_l':((1,0,0),-a),'lowerarm_r':((1,0,0),-a)}
    if u: q['upperarm_l']=((1,0,0),-u); q['upperarm_r']=((1,0,0),-u)
    M=pose(q); assemble(M,['jacket','jackettrim','hat','boots','pants','belt']) if WHO=='walt' else assemble_toby(M); studio(); shot(OUT+'n.jpg',(.05,-.1,1.3),1.9,40,6,60,(400,430),8); im.append(Image.open(OUT+'n.jpg').copy())
sheet(im,OUT+'bend.jpg')
