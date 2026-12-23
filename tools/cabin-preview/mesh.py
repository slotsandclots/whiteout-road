# meshes of one person as raw arrays for the preview: position, normal, colour, up to 4 weights onto the body's bones (+ jaw, eyes)
import bpy,sys,numpy as np,os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
R='/mnt/project-files/characters/'
SKIN={'walt':(178,128,104),'dale':(176,122,100),'mara':(196,148,122),'irene':(192,150,130),'toby':(200,156,134),'vivian':(150,104,80)}
for n in sys.argv[1:] or ['walt','mara','dale','irene','toby','vivian']:
    d=f'{R}{n}/import/'; N=n.capitalize()
    names=[l.split()[0] for l in open(f'/tmp/cab/{n}.skel').read().splitlines()[1:]]; ix={b:i for i,b in enumerate(names)}
    J=len(names); extra={'jaw':J,'el':J+1,'er':J+2}
    V=[];NN=[];C=[];WI=[];WW=[];F=[];base=0
    for part in [p[:-4] for p in sorted(os.listdir(d)) if p.endswith('.fbx')]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=d+part+'.fbx')
        eye={}
        for a in bpy.data.objects:
            if a.type=='ARMATURE':
                for b in a.data.bones:
                    if b.name in('FACIAL_C_Jaw','FACIAL_L_Eye','FACIAL_R_Eye'): eye[b.name]=b.head_local[:]
        if eye: open(f'/tmp/cab/{n}.pts','w').write(''.join(f'{v[0]} {-v[1]} {v[2]}\n' for v in (eye['FACIAL_C_Jaw'],eye['FACIAL_L_Eye'],eye['FACIAL_R_Eye'])))
        for o in bpy.data.objects:
            if o.type!='MESH': continue
            me=o.data; me.calc_loop_triangles(); nv=len(me.vertices)
            v=np.empty(nv*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)*[1,-1,1]
            no=np.empty(nv*3,'f4'); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)*[1,-1,1]
            t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
            tl=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('loops',tl)
            tm=np.empty(len(me.loop_triangles),'i4'); me.loop_triangles.foreach_get('material_index',tm)
            uv=np.empty(len(me.loops)*2,'f4'); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
            vu=np.zeros((nv,2),'f4'); vu[t.reshape(-1)]=uv[tl]
            col=np.full((nv,3),120,'u1'); keep=np.ones(len(t),bool)
            for m,mat in enumerate(me.materials):
                q=np.unique(t[tm==m]); nm=mat.name if mat else ''
                if not len(q): continue
                tex=d+'T_'+nm[2:].split('.')[0]+'_D.png'
                if any(k in nm for k in('saliva','eyeshell','eyeEdge','eyelashes','cartilage')): keep&=tm!=m
                elif 'teeth' in nm: col[q]=(150,120,112)
                elif 'eye' in nm:
                    e=np.array(eye['FACIAL_L_Eye' if 'Left' in nm else 'FACIAL_R_Eye'])*[1,-1,1]; r=v[q]-e; r/=np.linalg.norm(r,axis=1)[:,None]
                    col[q]=np.where(r[:,1:2]>.985,[[12,10,10]],np.where(r[:,1:2]>.90,[[70,52,40]],[[205,200,196]]))
                elif os.path.exists(tex):
                    im=np.asarray(Image.open(tex).convert('RGB').resize((1024,1024))); col[q]=im[((1-vu[q,1])%1*1023).astype(int),(vu[q,0]%1*1023).astype(int)]
                elif 'head' in nm.lower():
                    base_c=np.array(SKIN[n]); lip=eye and None; col[q]=base_c
                else: col[q]=(70,66,62); print(n,part,'no texture',nm)
            wi=np.zeros((nv,4),'i4'); ww=np.zeros((nv,4),'f4')
            arm=o.find_armature()
            if arm:
                mp=[]
                for g in o.vertex_groups:
                    b=arm.data.bones.get(g.name); k=ix.get('head')
                    while b:
                        if b.name=='FACIAL_C_Jaw': k=J; break
                        if b.name=='FACIAL_L_Eye': k=J+1; break
                        if b.name=='FACIAL_R_Eye': k=J+2; break
                        if b.name in ix: k=ix[b.name]; break
                        b=b.parent
                    mp.append(k)
                for i,vx in enumerate(me.vertices):
                    acc={}
                    for g in vx.groups: acc[mp[g.group]]=acc.get(mp[g.group],0)+g.weight
                    top=sorted(acc.items(),key=lambda a:-a[1])[:4]; s=sum(w for _,w in top) or 1
                    for k,(b,w) in enumerate(top): wi[i,k]=b; ww[i,k]=w/s
            else: wi[:,0]=ix['head']; ww[:,0]=1
            V.append(v);NN.append(no);C.append(col);WI.append(wi);WW.append(ww);F.append(t[keep][:,[0,2,1]]+base);base+=nv
    a=[np.concatenate(x) for x in(V,NN,C,WI,WW,F)]
    with open(f'/tmp/cab/{n}.mesh','wb') as f:
        np.array([len(a[0]),len(a[5])],'i4').tofile(f); a[0].astype('f4').tofile(f);a[1].astype('f4').tofile(f);a[2].astype('u1').tofile(f);a[3].astype('i4').tofile(f);a[4].astype('f4').tofile(f);a[5].astype('i4').tofile(f)
    print(n,len(a[0]),len(a[5]))
