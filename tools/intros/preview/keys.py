import json,re,subprocess,os
from marks import lines
R=re.compile(r'^([a-z]+)(?:\.([\w.]+))?([+-][\d.]+)?$')
for o in('hospital','funeral'):
  I=json.load(open(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))+f'/data/intro_{o}.json')); ids={s['id'] for s in I['shots']}
  ks={}
  def w(v,path):
    if isinstance(v,str):
      m=R.match(v)
      if m and m[1] in ids: ks.setdefault(v,path)
    for k,x in (v.items() if isinstance(v,dict) else enumerate(v) if isinstance(v,list) else ()): w(x,f'{path}/{k}')
  w(I,'')
  for r in('.',):
    p='./prev'
    out=subprocess.run([p,o,'1'],capture_output=True,text=True); t=out.stdout+out.stderr
    S={m[0]:[float(x) for x in m[1:]] for m in re.findall(r"shot '(\w+)' ([\d.]+) to ([\d.]+) s, talk ends ([\d.]+), quiet from (\d+\.\d+)",t)}
    assert len(S)==len(ids),S
    N=lines(I,t)
    for k in sorted(ks):
      m=R.match(k); a,b,s,q=S[m[1]]; T=({None:a,'said':s,'quiet':q,'end':b}[m[2]] if m[2] in(None,'said','quiet','end') else N[m[1],m[2].split('.')[0]]['.' in m[2]])+float(m[3] or 0)
      if T>b+.05 or T<a-.05: print(o,r,k,ks[k],'%.2f outside %.2f-%.2f'%(T,a,b))
  print(o,len(ks),'keys')
