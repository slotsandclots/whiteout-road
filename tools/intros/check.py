"""The numbers of both intros: are props and people switched only on cuts, does every movement and person exist. Needs preview/build.sh first."""
import json,subprocess,re,sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.dirname(os.path.dirname(HERE))+'/data/'; sys.path.insert(0,HERE+'/preview'); from marks import lines
for o in('hospital','funeral'):
    out=subprocess.run(['./prev',o,'1'],cwd=HERE+'/preview/build',capture_output=True,text=True); clk={}
    for m in re.finditer(r"shot '(\w+)' ([\d.]+) to ([\d.]+) s, talk ends ([\d.]+), quiet from ([\d.]+)\.",out.stderr): clk[m[1]]=dict(start=float(m[2]),end=float(m[3]),said=float(m[4]),quiet=float(m[5]))
    N=lines(json.load(open(D+'intro_%s.json'%o)),out.stdout+out.stderr)
    def at(t):
        if isinstance(t,(int,float)): return t
        m=re.match(r'(\w+)(?:\.([\w.]+))?([+-][\d.]+)?$',t); return (clk[m[1]][m[2] or 'start'] if m[2] in(None,'said','quiet','end') else N[m[1],m[2].split('.')[0]]['.' in m[2]])+float(m[3] or 0)
    d=json.load(open(D+'intro_%s.json'%o)); cuts=[0]
    for s in d['shots']: cuts+=[clk[s['id']]['start'],clk[s['id']]['end']]+[at(c['t']) for c in s['cams'] if 't' in c]
    bad=0
    for k in('props','cast'):
        for e in d[k]:
            for q in('on','off','from','until'):
                if q in e and min(abs(at(e[q])-c) for c in cuts)>.06: print(o,k,q,e[q],e.get('who') or e['shape'],e.get('glow','')); bad+=1
    mv=json.load(open(D+'moves_%s.json'%o)); ppl=json.load(open(D+'wreck_people.json'))['people']
    for e in d['cast']:
        assert e['who'] in ppl or e['who'] in d['people'],e['who']
        for x in e.get('does',[]): assert 'move' not in x or x['move'] in mv,x
        # is a movement over before the shot is, without holding?
    print(o,'length',max(c['end'] for c in clk.values()),'not on a cut:',bad,'people on screen at once:',max(sum(1 for e in d['cast'] if at(e.get('from',0))<=t<at(e.get('until',1e6))) for t in [c+.1 for c in cuts]))
    low=subprocess.run(['./prev',o,'1','low'],cwd=HERE+'/preview/build',capture_output=True,text=True); print(low.returncode,[l for l in low.stderr.split('\n') if 'Warn' in l][:3])
