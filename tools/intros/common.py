import json,random
def dump(d,path):
    """One entry a line, like the Checkpoint's file."""
    j=lambda v:json.dumps(v,ensure_ascii=False)
    try: own=json.load(open(path)).get('own') # the modelled room, kept by the thread "Make camps and stops look realistic"
    except FileNotFoundError: own=None
    if own is not None: d={**d,'own':own}
    out=['{']; ks=list(d)
    for n,k in enumerate(ks):
        v=d[k]; e=',' if n<len(ks)-1 else ''
        if isinstance(v,list) and v and isinstance(v[0],(dict,)): out.append(' %s: ['%j(k)); out+=['  '+j(x)+(',' if i<len(v)-1 else '') for i,x in enumerate(v)]; out.append(' ]'+e)
        elif k in('people','make'): out.append(' %s: {'%j(k)); it=list(v.items()); out+=['  %s: %s%s'%(j(a),j(b),',' if i<len(it)-1 else '') for i,(a,b) in enumerate(it)]; out.append(' }'+e)
        elif k=='kits':
            out.append(' "kits": {'); it=list(v.items())
            for i,(a,b) in enumerate(it): out.append('  %s: ['%j(a)); out+=['   '+j(x)+(',' if q<len(b)-1 else '') for q,x in enumerate(b)]; out.append('  ]'+(',' if i<len(it)-1 else ''))
            out.append(' }'+e)
        else: out.append(' %s: %s%s'%(j(k),j(v),e))
    out.append('}'); open(path,'w',newline='\n').write('\n'.join(out)+'\n'); json.load(open(path))
def box(at,size,color=None,**k): return {'shape':'box','at':at,'size':size,**({'color':color} if color else {}),**k}
def cyl(at,size,color=None,**k): return {'shape':'cylinder','at':at,'size':size,**({'color':color} if color else {}),**k}
def sph(at,size,color=None,**k): return {'shape':'sphere','at':at,'size':size,**({'color':color} if color else {}),**k}
LET={'A':[[[0,0],[.5,1],[1,0]],[[.2,.4],[.8,.4]]],'L':[[[0,1],[0,0],[.9,0]]],'P':[[[0,0],[0,1],[.8,1],[.9,.75],[.8,.5],[0,.5]]],'T':[[[0,1],[1,1]],[[.5,1],[.5,0]]],'I':[[[.3,1],[.3,0]]],'E':[[[.9,1],[0,1],[0,0],[.9,0]],[[0,.52],[.7,.52]]],'N':[[[0,0],[0,1],[.9,0],[.9,1]]],'S':[[[.9,.9],[.5,1],[.05,.8],[.15,.55],[.8,.42],[.9,.15],[.45,0],[0,.12]]],'O':[[[.45,1],[.05,.75],[.05,.25],[.45,0],[.9,.25],[.9,.75],[.45,1]]],'U':[[[0,1],[0,.2],[.4,0],[.85,.2],[.85,1]]],'B':[[[0,0],[0,1],[.7,.95],[.75,.65],[.1,.52],[.85,.45],[.85,.08],[0,0]]],'Y':[[[0,1],[.45,.5],[.9,1]],[[.45,.5],[.4,0]]],'6':[[[.8,.95],[.3,.75],[.05,.3],[.3,0],[.8,.1],[.85,.4],[.5,.52],[.1,.35]]]}
def write(text,x,y,h,seed=3,slant=.12):
    r=random.Random(seed); o=[]; w=h*.62
    for ch in text:
        if ch!=' ':
            for ln in LET[ch]: o.append([[round(x+px*w+py*h*slant+r.uniform(-.3,.3),1),round(y+py*h+r.uniform(-.4,.4),1)] for px,py in ln])
        x+=w*(1.35 if ch not in ' I' else .95)
    return o,x

def model(name,at,**k): return {'shape':'model','mesh':'/Game/Own/Intro_props/SM_'+name,'at':at,**k}
