import json,math,random,os
DATA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','data','')
def v(x): return round(x,2) if isinstance(x,float) else x
def clean(o):
    if isinstance(o,dict): return {k:clean(x) for k,x in o.items()}
    if isinstance(o,(list,tuple)): return [clean(x) for x in o]
    if isinstance(o,float):
        r=round(o,3); return int(r) if r==int(r) else r
    return o
def dump(d,path):
    d=clean(d); out=['{']; ks=list(d)
    for i,k in enumerate(ks):
        c=',' if i<len(ks)-1 else ''; x=d[k]
        if isinstance(x,list) and x and isinstance(x[0],dict) : 
            out.append(' %s: ['%json.dumps(k)); out+= ['  '+json.dumps(e,ensure_ascii=False)+(',' if j<len(x)-1 else '') for j,e in enumerate(x)]; out.append(' ]'+c)
        elif isinstance(x,dict) and k in('people','make'):
            out.append(' %s: {'%json.dumps(k)); kk=list(x); out+=['  %s: %s%s'%(json.dumps(a),json.dumps(x[a]),',' if j<len(kk)-1 else '') for j,a in enumerate(kk)]; out.append(' }'+c)
        else: out.append(' %s: %s%s'%(json.dumps(k),json.dumps(x,ensure_ascii=False),c))
    open(path,'w',newline='\n').write('\n'.join(out+['}'])+'\n')
def box(at,size,color=None,**k): return dict(shape='box',at=list(at),size=list(size),**({'color':color} if color else {}),**k)
def cyl(at,size,color=None,**k): return dict(shape='cylinder',at=list(at),size=list(size),**({'color':color} if color else {}),**k)
def sph(at,size,color=None,**k): return dict(shape='sphere',at=list(at),size=list(size),**({'color':color} if color else {}),**k)
def grp(id,at,**k): return dict(id=id,shape='group',at=list(at),**k)
def say(id,who,text,gap=.5,**k): return dict(id=id,who=who,text=text,gap=gap,**k)
def radio(id,line,gap=.5): return dict(id=id,line=line,gap=gap)
SNOW=[.8,.84,.92]
def snow(at,size,tile=2,**k): return sph(at,size,SNOW,surface='snow_ground',tile=tile,**k)
