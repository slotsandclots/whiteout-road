"""Vivian's long camel coat: wide lapels over a black turtleneck, double row of buttons, slanted pockets."""
from wool import *
reset(); c=Coat(); uv=unwrap(c.R,c.F,c.region()); hz=c.A[c.hem][:,2].mean(); zt=c.R[c.neck][c.R[c.neck][:,1].argmin(),2]-.006; zb=c.S[2]-.235; print('front',zt,'hem',hz)
BASE,PALE=(.40,.235,.115),(.55,.36,.20)
c.top((.62,.62,.36,.16),1.28,.15,.002)
edge(c,-.075,.088,zb+.02,hz+.004,(.02,.80,.58,.17)); lapels(c,zt,zb,.062,.0,.088,(.02,.30,.58,.115),(.62,.80,.24,.18))

c.close=.93; a=np.linspace(.42,2*np.pi-.42,96)
def col(x):
    k=abs(x-np.pi)/(np.pi-.42); f=1+.30*np.clip((k-.55)/.45,0,1); h=1-.45*np.clip((k-.6)/.4,0,1)
    return [(.004,-.014),(-.004,.004),(-.005,.022*h),(-.003,.036*h),(.004,.043*h),(.012,.041*h),(.020,.030*h),(.028*f,.010*h),(.036*f,-.012),(.043*f,-.032),(.0405*f,-.034),(.030*f,-.010),(.018,.010*h)]
Q=c.closed(c.sweep(a,col)); c.sheet(Q,(.02,.02,.96,.24),lift=.0045)
for i,z in enumerate((zb-.035,zb-.150,zb-.265)): [button(c,x,z,.0135,(.95,.95),.0115 if x>0 else .0075) for x in(.052,-.052)]
for s in(1,-1): welt(c,s,.135,zb-.13,(.62+.12*(s<0),.30,.11,.24))
for s in(1,-1): pass
c.knit_cuffs((0.8, 0.985, 0.08, 0.012),.024,.050,.5)
c.put(uv,.0045); paint(c,uv,BASE,PALE,dirt=.30)
SZ=1024; yy,xx=np.mgrid[0:SZ,0:SZ]/SZ; yy=1-yy; C_,H=cloth(SZ,BASE,PALE); ro=np.full((SZ,SZ),.9); me=np.zeros((SZ,SZ))
hems(C_,H,xx,yy,((.02,.80,.58,.17,.85,.163),(.02,.30,.278,.115,.22,.09),(.3216,.30,.278,.115,.22,.09),(.62,.30,.11,.24,.03,.15),(.74,.30,.11,.24,.03,.15)))
m=((yy>.61)&(xx>.61)&(xx<.99)&(yy<.79))|((yy>.79)&(xx>.61)&(xx<.88)); rib=np.where(yy>.79,np.sin(yy*2*np.pi*150),np.sin(xx*2*np.pi*95)); C_[m]=(np.array([.016,.016,.018])*(1+.30*rib+.1*noise(SZ,1.2,4))[...,None])[m]; H[m]=(.0004*rib)[m]
m=(xx>.9)&(yy>.9); C_[m]=[.075,.045,.022]; ro[m]=.35; H[m]=0; ribs(C_,H,xx,yy,(0.8, 0.985, 0.08, 0.012),(0.016, 0.016, 0.018)); save('Vivian_JacketTrim',np.clip(C_,0,1),H,ro,.0007,1,me)
