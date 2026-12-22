"""Toby's own skin: painted from the shape of his face, because every skin in the pack is a grown person's. Run after toby_face.py. Writes T_Toby_Skin_*"""
from walt import *
from scipy.ndimage import gaussian_filter as gf
reset(); o,L=add_face(None); c_h=B[bi('head')][:3,3]; L=c_h+(L-c_h)/1.13          # add_face shows the head as large as the game does; the paint is placed on the plain one
me=o.data; idx=[i for i,m in enumerate(me.materials) if 'skinP' in m.name or 'Skin' in m.name]
uvl=np.zeros(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uvl); uvl=uvl.reshape(-1,2); P0=[p for p in me.polygons if p.material_index==0]; F=[tuple(p.vertices) for p in P0]; uv=np.vstack([uvl[p.loop_start:p.loop_start+p.loop_total] for p in P0]); print('uv',uv.min(0),uv.max(0),len(F))
N=normals(L,F); used=np.unique(np.concatenate([np.array(f) for f in F])); near=cKDTree(L[used]).query(L[used],60)[1]; mean=L[used][near].mean(1); hol=np.zeros(len(L)); hol[used]=((mean-L[used])*N[used]).sum(1)
SZ=2048; (p,n,h),mask,tx=raster(uv,F,[L,N,hol],SZ); x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]
g=lambda c,r:np.exp(-(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2)/2)
f1,f2,f3=noise(SZ,45,1),noise(SZ,9,2),noise(SZ,1.6,3); base=np.array([.50,.262,.168]); col=base*(1+.035*f1+.02*f2)[...,None]
def tint(k,c,a): 
    global col; col=col+(np.array(c)-col)*(np.clip(k,0,1)*a)[...,None]
tint(g((.047,-.085,1.655),(.017,.03,.014)),(.52,.180,.115),.60); tint(g((0,-.128,1.668),(.012,.014,.010)),(.52,.185,.120),.50); tint((x>.076)*(z>1.64)*(y>-.03)*(y<.035)*(z<1.73),(.50,.185,.120),.5); tint(g((0,-.10,1.608),(.012,.02,.008)),(.50,.21,.135),.25)
LIP=np.load(WORK+'lips.npy') if os.path.exists(WORK+'lips.npy') else None
zm=1.6318; up=(z>=zm); bow=np.where(up,.0066-.0012*np.exp(-(x/.0035)**2),.0072)*np.sqrt(np.clip(1-(x/.0215)**2,0,1)); lip=1/(1+np.exp((np.abs(z-zm)-bow)/.0009))*(y<-.085)*(x<.0215); tint(lip,(.42,.150,.110),.65); tint(np.exp(-((z-zm)/.0010)**2)*(x<.022)*(y<-.08),(.25,.08,.06),.35)
# freckles over the nose and cheeks
rn=np.random.default_rng(4); FR=L[used]; fm=(np.abs(FR[:,0])<.060)&(FR[:,1]<-.070)&(FR[:,2]>1.650)&(FR[:,2]<1.690); pts=FR[fm][rn.choice(fm.sum(),150)]+rn.normal(0,.0015,(150,3)); d,i=cKDTree(pts).query(p.reshape(-1,3)[::1],distance_upper_bound=.003); rr=rn.uniform(.0006,.0013,151); al=rn.uniform(.25,.65,151); fr=(np.exp(-(np.where(np.isfinite(d),d,1)/rr[i])**2)*al[i]).reshape(SZ,SZ); tint(fr,(.33,.150,.075),1)
line=np.interp(y,[-.115,-.095,-.070,-.045,-.022,.000,.020,.040,.075],[1.758,1.760,1.752,1.722,1.672,1.690,1.690,1.645,1.630]); sc=1/(1+np.exp((line+.002-z)/.0060))*(1-(x>.080)*(y>-.03)*(y<.03)*(z<1.712)); tint(sc,(.07,.040,.022),.85)
# brows: single short hairs, growing outwards and slightly up
from skimage.draw import line_aa
ink=np.zeros((SZ,SZ)); pt=p.reshape(-1,3); sel=np.nonzero(((np.abs(z-(1.7165+.13*(x-.014)-12*np.clip(x-.036,0,1)**2))<.0030)&(x>.014)&(x<.055)&(y<-.075)&mask).ravel())[0]; tr=cKDTree(pt[sel]); rb=np.random.default_rng(8)
for q in rb.choice(len(sel),900):
    a=pt[sel[q]]; X_=abs(a[0]); sd=np.sign(a[0]); th=.75-13*max(0,X_-.030)+rb.normal(0,.16); ln_=rb.uniform(.0035,.0065); e=a+[sd*ln_*math.cos(th),0,ln_*math.sin(th)*(.8 if a[2]<1.7185 else .15)]; k=sel[tr.query(e)[1]]; r0,c0=divmod(int(sel[q]),SZ); r1,c1=divmod(int(k),SZ)
    if abs(r0-r1)+abs(c0-c1)>70: continue
    rr,cc,vv=line_aa(r0,c0,r1,c1); ink[rr,cc]=np.maximum(ink[rr,cc],vv*rb.uniform(.5,.95))
br=np.exp(-((z-(1.7168+.13*(x-.014)-12*np.clip(x-.036,0,1)**2))/.0022)**2)*np.clip((x-.012)/.006,0,1)*np.clip((.056-x)/.012,0,1)*(y<-.075); tint(br,(.20,.105,.060),.42); tint(gf(ink,.55)*1.5*(y<-.070)*(z>1.700)*(z<1.735),(.085,.045,.024),.95)
col*=(1-np.clip(h*40,0,.10))[...,None]*np.array([1,.96,.95])
tee=1/(1+np.exp(-((1.512+.012*np.clip(y/.05,-1,1)-z)/.0007))); rib=np.exp(-((1.506+.012*np.clip(y/.05,-1,1)-z)/.0045)**4); tint(tee,(.075,.082,.095),1); col*=(1-.25*tee*rib)[...,None]          # a T-shirt where the jacket is open at the neck
pore=.000018*f3*np.clip(1-sc,0,1); ro=np.clip(.52+.03*f2-.10*lip+.25*sc-.05*g((0,-.12,1.70),(.02,.03,.04)),0,1); save('Toby_Skin',np.clip(col,0,1),pore,ro,tx); print('texel mm',tx*1000)
