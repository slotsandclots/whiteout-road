import sys,json,math,subprocess,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,'tools/anim'); sys.dont_write_bytecode=True
import cam; from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
d=json.load(open('data/scenes.json'))['scenes']; W,H=384,216
def boxes(v):
  st=v.get('set',{}); kits=st.get('kits',{}); out=[]
  def add(p,o,yaw):
    if 'size' not in p: return
    a=p['at']; q=math.radians(yaw); r=p.get('rot',[0,0,0]); w=math.radians(yaw+r[1]); s=p['size']; az=a[2] if len(a)>2 else 0; oz=o[2] if len(o)>2 else 0
    c=(o[0]+a[0]*math.cos(q)-a[1]*math.sin(q),o[1]+a[0]*math.sin(q)+a[1]*math.cos(q),az+oz)
    pi,ro=math.radians(r[0]),math.radians(r[2]); cp,sp,cr,sr,cy,sy=math.cos(pi),math.sin(pi),math.cos(ro),math.sin(ro),math.cos(w),math.sin(w)
    X=(cp*cy,cp*sy,sp);Y=(sr*sp*cy-cr*sy,sr*sp*sy+cr*cy,-sr*cp);Z=(-(cr*sp*cy+sr*sy),cy*sr-cr*sp*sy,cr*cp)
    out.append(({'box':0,'sphere':1,'cylinder':2,'cone':1}.get(p.get('shape','box'),0),c,[t*s[0]/2 for t in X],[t*s[1]/2 for t in Y],[t*s[2]/2 for t in Z],[max(.05,q2*1.5) for q2 in p.get('color',[.2,.2,.2])[:3]]))
  for p in st.get('props',[]):
    if 'kit' in p: [add(q,p['at'],p.get('yaw',(p.get('rot') or [0,0,0])[1])) for q in kits.get(p['kit'],[])]
    else: add(p,(0,0,0),0)
  return out
def one(a):
  k,i=a; v=d[k]; c=v['shots'][min(i,len(v['shots'])-1)]; p,l=c['from'],c['look']; h=math.hypot(l[0]-p[0],l[1]-p[1]); pit=math.degrees(math.atan2(l[2]-p[2],h))-c['fov']*.12
  L=[l[0],l[1],p[2]+h*math.tan(math.radians(pit))]; o=['C %f %f %f %f %f %f %f 0'%(*p,*L,c['fov'])]
  P=lambda k,c,x,y,z,col:o.append('P %d '%k+' '.join('%.3f'%t for t in (*c,*x,*y,*z,*col))+' 0')
  P(0,(p[0],p[1],-3),(20000,0,0),(0,20000,0),(0,0,1.5),(.6,.7,.8)); o.append('L 0 %.1f %.1f %.1f 0 0 -1 60 2500 60 1 .8 .6 0'%(p[0],p[1],p[2]+90))
  B=boxes(v)
  for b in v.get('buildings',[]):
    w=math.radians(b['yaw']); s=b['size']; X=(math.cos(w),math.sin(w)); B.append((0,(b['at'][0]-X[0]*s[0]/2*0,b['at'][1]-X[1]*s[0]/2*0,s[2]/2),(X[0]*s[0]/2,X[1]*s[0]/2,0),(-X[1]*s[1]/2,X[0]*s[1]/2,0),(0,0,s[2]/2),(.3,.2,.15)))
  for q in v.get('vehicles',[])+[dict(at=v['car']['at'],yaw=v['car']['yaw'])]:
    if k in('avalanche','hospital','funeral','iceroad_lake') : continue
    w=math.radians(q['yaw']); X=(math.cos(w),math.sin(w)); z=80+q.get('z',0); B.append((0,(q['at'][0],q['at'][1],z),(X[0]*230,X[1]*230,0),(-X[1]*95,X[0]*95,0),(0,0,75),(.25,.05,.05)))
  if v.get('dry') and 'set' not in v:
    pass
  for b in B: P(*b)
  lab=[]; COL=[(.5,.1,.05),(.1,.4,.15),(.5,.5,.4),(.1,.3,.5),(.4,.2,.4),(.5,.35,.05),(.2,.2,.25),(.5,.3,.3)]
  for j,(n,x,y,z,ht,yaw,kk) in enumerate(cam.people(v)):
    col=COL[j%8]; P(1,(x,y,z+ht-13),(11,0,0),(0,11,0),(0,0,13),(.6,.42,.33)); P(2,(x,y,z+(ht-30)/2),(17,0,0),(0,17,0),(0,0,(ht-30)/2),col); lab.append((n,x,y,z+ht))
  f='/tmp/pv/q_%s%d.ppm'%(k,i); o.append('W %d %d 1.3 %s'%(W,H,f)); subprocess.run(['/tmp/pv/rt'],input='\n'.join(o),text=True); im=Image.open(f).convert('RGB'); im.load(); os.remove(f); D=ImageDraw.Draw(im); D.rectangle((0,0,W,int(H/2*(1-.74))),fill=(0,0,0)); D.text((4,3),'%s cam %d'%(k,i),fill=(255,255,255))
  for n,x,y,z in lab:
    a=cam.proj(c,(x,y,z)); 
    if a and abs(a[0])<1: D.text((W/2*(1+a[0])-4,max(16,H/2-(H/2-0)*a[1]*0+0) if 0 else 30),n,fill=(255,220,90))
  return im
if __name__=='__main__':
  out,cols=sys.argv[1],int(sys.argv[2]); J=[(a.split(':')[0],int(a.split(':')[1])) for a in sys.argv[3:]]
  with ThreadPoolExecutor(4) as E: ims=list(E.map(one,J))
  S=Image.new('RGB',(cols*W,-(-len(ims)//cols)*H)); [S.paste(m,(n%cols*W,n//cols*H)) for n,m in enumerate(ims)]; S.save(out)
