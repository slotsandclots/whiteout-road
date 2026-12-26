"""Pictures of a stranger. make.py <person> look.py <views> [pose]; views as in toby.py, e.g. full,front,face,rear"""
import toby
from toby import *
toby.NAMES[:]=['jacket','jackettrim','pants','boots','top','skirt','hat','pack']; dz=-.115 if WEAR[4].startswith('f_') else 0
for k in('q','face','side','hood','chest'): t,*r=VIEWS[k]; VIEWS[k]=((t[0],t[1],t[2]+dz+.01),*r)
VIEWS['crown']=((0,.02,1.72+dz),1.0,190,38,(700,800),85); VIEWS['face']=((0,-.03,1.655+dz),.85,14,1,(760,800),85)
def tint_face(M):
    """colour for the pictures only: blood in cheeks, nose, ears and lips, shadow round the eyes, spots with age. In the game the pack's own skin lies on the face"""
    from mix import Frame
    o=next(x for x in bpy.data.objects if x.type=='MESH' and any('eyeP' in m.name for m in x.data.materials)); H=np.linalg.inv(M[bi('head')]); P=coords(o); Q=Frame(WEAR[4]).to(P@H[:3,:3].T+H[:3,3]); X,y,z=np.abs(Q[:,0]),Q[:,1],Q[:,2]; r=np.random.default_rng(6); age=ME['face'].get('age',0)
    g=lambda c,s_:np.exp(-(((X-c[0])/s_[0])**2+((y-c[1])/s_[1])**2+((z-c[2])/s_[2])**2)/2); K=np.ones((len(P),3))
    def t(k,c): K[:]*=1+k[:,None]*(np.array(c)-1)
    bl=ME['face'].get('blush',1.); t(bl*g((.045,-.09,1.655),(.016,.03,.013)),(1.03,.77,.72)); t(bl*g((0,-.135,1.655),(.013,.016,.011)),(1.03,.76,.72)); t((X>.076)*(y>-.03)*(y<.04)*np.clip((z-1.63)/.01,0,1)*(z<1.73),(1.0,.72,.68)); t(g((.034,-.105,1.683),(.014,.03,.006)),(.86,.74,.78)); t(g((.034,-.105,1.712),(.018,.03,.006)),(.95,.84,.82))
    front=(X<.004)&(y<-.10)&(z>1.608)&(z<1.620); seam=z[front][np.argmax([y[front&(np.abs(z-q)<.0012)].min() if (front&(np.abs(z-q)<.0012)).any() else -9 for q in z[front]])] if front.any() else 1.614; t(np.exp(-((z-seam-.0015)/(.0090*np.sqrt(np.clip(1-(X/.026)**2,.01,1))))**4)*(X<.025)*(y<-.085),(.86,.56,.55))
    if ME['face'].get('beard',{}).get('only')=='shade': top=np.interp(X,[0,.02,.034,.050,.066,.080],[1.646,1.643,1.630,1.640,1.662,1.690]); so=lambda v,w:1/(1+np.exp(-v/w)); t(.62*so(top-z,.0035)*so(z-1.568,.005)*so(-.012-y,.006)*(1-np.exp(-((z-seam)/.0085)**4)*(X<.027)),(.70,.72,.77))
    if age>.4:
        c=P[r.choice(np.nonzero((y<.02)&(z>1.60))[0],70)]; d,i=cKDTree(c).query(P); rr=r.uniform(.0010,.0030,70); t(np.exp(-(d/rr[i])**2)*r.uniform(.2,.6,70)[i]*min(age,1),(.62,.50,.42))
    a=o.data.color_attributes.new('tint','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[K,np.ones(len(K))].astype(np.float32).ravel())
    for m in {m for m in o.data.materials if m.name.startswith('skinP')}:
        n=m.node_tree; b=n.nodes['Principled BSDF']; l=b.inputs['Base Color'].links[0]; src=l.from_socket; v=n.nodes.new('ShaderNodeVertexColor'); v.layer_name='tint'; x=n.nodes.new('ShaderNodeVectorMath'); x.operation='MULTIPLY'; n.links.new(src,x.inputs[0]); n.links.new(v.outputs[0],x.inputs[1]); n.links.new(x.outputs[0],b.inputs['Base Color'])
if __name__=='__main__':
    M=pose(POSES[sys.argv[2] if len(sys.argv)>2 else 'arms']); reset(); assemble_toby(M); tint_face(M); studio(); im=[]; n=int(os.environ.get('SAMPLES','12'))
    for v in sys.argv[1].split(','): t,d,a,e,rs,ln=VIEWS[v]; shot(OUT+'w_%s.jpg'%v,t,d,a,e,ln,rs,n); im.append(Image.open(OUT+'w_%s.jpg'%v))
    sheet(im,OUT+'look.jpg')
