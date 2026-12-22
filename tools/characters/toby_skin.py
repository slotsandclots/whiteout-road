"""Toby's own skin: painted from the shape of his face, because every skin in the pack is a grown person's. Run after toby_face.py. Writes T_Toby_Skin_*"""
from walt import *
reset(); o,L=add_face(None); me=o.data; idx=[i for i,m in enumerate(me.materials) if 'skinP' in m.name or 'Skin' in m.name]
uvl=np.zeros(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uvl); uvl=uvl.reshape(-1,2); P0=[p for p in me.polygons if p.material_index==0]; F=[tuple(p.vertices) for p in P0]; uv=np.vstack([uvl[p.loop_start:p.loop_start+p.loop_total] for p in P0]); print('uv',uv.min(0),uv.max(0),len(F))
N=normals(L,F); used=np.unique(np.concatenate([np.array(f) for f in F])); near=cKDTree(L[used]).query(L[used],60)[1]; mean=L[used][near].mean(1); hol=np.zeros(len(L)); hol[used]=((mean-L[used])*N[used]).sum(1)
SZ=2048; (p,n,h),mask,tx=raster(uv,F,[L,N,hol],SZ); x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]
g=lambda c,r:np.exp(-(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2)/2)
f1,f2,f3=noise(SZ,45,1),noise(SZ,9,2),noise(SZ,1.6,3); base=np.array([.60,.335,.215]); col=base*(1+.035*f1+.02*f2)[...,None]
def tint(k,c,a): 
    global col; col=col+(np.array(c)-col)*(np.clip(k,0,1)*a)[...,None]
tint(g((.047,-.085,1.655),(.017,.03,.014)),(.60,.225,.150),.55); tint(g((0,-.128,1.668),(.012,.014,.010)),(.60,.235,.160),.45); tint((x>.076)*(z>1.64)*(y>-.03)*(y<.035)*(z<1.73),(.58,.22,.15),.5); tint(g((0,-.10,1.608),(.012,.02,.008)),(.60,.26,.175),.25)
LIP=np.load(WORK+'lips.npy') if os.path.exists(WORK+'lips.npy') else None
zm=1.6272; up=(z>=zm); bow=np.where(up,.0066-.0012*np.exp(-(x/.0035)**2),.0072)*np.sqrt(np.clip(1-(x/.0215)**2,0,1)); lip=1/(1+np.exp((np.abs(z-zm)-bow)/.0009))*(y<-.085)*(x<.0215); tint(lip,(.50,.200,.150),.60); tint(np.exp(-((z-zm)/.0010)**2)*(x<.022)*(y<-.08),(.25,.08,.06),.35)
# freckles over the nose and cheeks
rn=np.random.default_rng(4); FR=L[used]; fm=(np.abs(FR[:,0])<.060)&(FR[:,1]<-.070)&(FR[:,2]>1.650)&(FR[:,2]<1.690); pts=FR[fm][rn.choice(fm.sum(),150)]+rn.normal(0,.0015,(150,3)); d,i=cKDTree(pts).query(p.reshape(-1,3)[::1],distance_upper_bound=.003); rr=rn.uniform(.0006,.0013,151); al=rn.uniform(.25,.65,151); fr=(np.exp(-(np.where(np.isfinite(d),d,1)/rr[i])**2)*al[i]).reshape(SZ,SZ); tint(fr,(.33,.150,.075),1)
line=np.interp(y,[-.115,-.095,-.070,-.045,-.022,.000,.020,.040,.075],[1.758,1.760,1.752,1.722,1.672,1.690,1.690,1.645,1.630]); sc=1/(1+np.exp((line+.002-z)/.0035))*(1-(x>.080)*(y>-.03)*(y<.03)*(z<1.712)); tint(sc,(.07,.040,.022),.85)
br=np.exp(-((z-(1.7165+.13*(x-.014)-12*np.clip(x-.036,0,1)**2))/.0022)**2)*(x>.015)*(x<.054)*(y<-.075); tint(br,(.16,.085,.045),.38)
col*=(1-np.clip(h*55,0,.22))[...,None]*np.array([1,.96,.95])
pore=.000018*f3*np.clip(1-sc,0,1); ro=np.clip(.52+.03*f2-.10*lip+.25*sc-.05*g((0,-.12,1.70),(.02,.03,.04)),0,1); save('Toby_Skin',np.clip(col,0,1),pore,ro,tx); print('texel mm',tx*1000)
