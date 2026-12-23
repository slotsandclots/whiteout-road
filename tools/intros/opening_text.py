"""Copies the spoken lines of both intros into the "cinematic" paragraphs of their opening, which is what a player who skips the film reads."""
import json,re,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
rl=json.load(open(R+'data/radio_lines.json'))['scenes']
for o in('hospital','funeral'):
    I=json.load(open(R+f'data/intro_{o}.json')); L=[]
    for s in I['shots']:
        for e in s.get('talk',[])+s.get('then',[]):
            if 'line' in e:
                t=[x for x in rl[o]['lines'] if x['id']==e['line']][0]['text']; L.append('@emil '+t if o=='funeral' else '# Tannoy: '+t)
            else: L.append('@%s %s'%(e['who'],e['text']))
    p=R+f'data/opening_{o}.json'; s=open(p,newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
    m=re.search(r'"cinematic": \[.*?\n  \]',s,re.S); s=s[:m.start()]+'"cinematic": ['+nl+(','+nl).join('    '+json.dumps(x,ensure_ascii=False) for x in L)+nl+'  ]'+s[m.end():]
    json.loads(s); open(p,'w',newline='').write(s)
