"""the talking face from four sides: tt3.py own (needs FACE_CLIP and FACE_DNA, see talk.py)"""
from talk import *
import sys
C=[({},0),({},40),({},90),({},150)]
k=sys.argv[1]; sheet_([[show(k,c,OUT+'tk_%s.jpg'%k,((a,0),))[0] for c,a in C]],OUT+'talk_%s.jpg'%k)
