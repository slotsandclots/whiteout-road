"""Puts a person with a coat together and photographs them: CHARACTER=<name> dale.py <views> [pose], or dale.py poses walk,sit,reach"""
from toby import *
import toby
toby.NAMES[:]=['jacket','jackettrim','pants','boots','hat','top','scarf','hair']
K=.12 if WHO in('mara','irene','vivian') else 0
def shift(v): t,d,a,e,rs,ln=v; return ((t[0],t[1],t[2]-K*t[2]/1.6),d,a,e,rs,ln)
if __name__=='__main__':
    im=[]
    if sys.argv[1]=='poses':
        for k in sys.argv[2].split(','): reset(); assemble_toby(pose(POSES[k])); studio(); shot(OUT+'p_%s.jpg'%k,(0,-.05,.95-K/2),4,40,4,58,(560,800),10); im.append(Image.open(OUT+'p_%s.jpg'%k))
        sheet(im,OUT+'poses.jpg')
    else:
        reset(); assemble_toby(pose(POSES['arms'])); studio()
        for v in sys.argv[1].split(','): t,d,a,e,rs,ln=shift(VIEWS[v]); shot(OUT+'w_%s.jpg'%v,t,d,a,e,ln,rs,12); im.append(Image.open(OUT+'w_%s.jpg'%v))
        sheet(im,OUT+'look.jpg')
