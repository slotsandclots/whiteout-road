"""Runs a preview command while the modelled props of an intro stand in the file as boxes; the file is put back afterwards.
    python3 models_as_boxes.py hospital "python3 ../shot.py hospital 5,20,40 out.png 900 3"
The command runs in preview/build."""
import json,sys,subprocess,os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
D=ROOT+'/data/intro_%s.json'%sys.argv[1]; keep=open(D).read(); d=json.loads(keep)
B=dict(Trail=[([756,0,.8],[1512,54,2],[.8,.84,.92])],Heap=[([0,-30,8],[120,60,16],[.8,.84,.92])],Bare_L=[([0,0,.1],[25,9,.4],[.06,.07,.08])],Bare_R=[([0,0,.1],[25,9,.4],[.06,.07,.08])],Drip_Bag=[([0,0,-15],[4,14,22],[.6,.68,.66])],Tray=[([0,0,1],[32,46,2],[.06,.08,.07]),([0,0,4],[22,36,5],[.7,.55,.36])],Case=[([0,0,0],[13,38,27],[.3,.32,.34])],Rafter_Long=[([0,0,0],[16,392,22],[.1,.07,.05])],Rafter_Half=[([0,0,0],[14,176,19],[.1,.07,.05])],Rafter_Stub=[([0,0,0],[14,128,19],[.1,.07,.05])],Plank_A=[([0,0,0],[11,138,2.6],[.12,.09,.06])],Plank_B=[([0,0,0],[10,96,2.4],[.12,.09,.06])],Blanket=[([36,0,68],[70,56,5],[.4,.02,.02]),([73,0,45],[5,58,46],[.4,.02,.02]),([36,29,52],[66,4,30],[.4,.02,.02]),([36,-29,52],[66,4,30],[.4,.02,.02])])
P=[]
for n,p in enumerate(d['props']):
    if p.get('shape')=='model':
        k=p.pop('mesh').split('SM_')[1]; p['shape']='group'; p.setdefault('id','mm%d'%n); P.append(p); P+=[{'shape':'box','at':a,'size':s,'color':c,'in':p['id']} for a,s,c in B[k]]
    else: P.append(p)
d['props']=P
try:
    open(D,'w').write(json.dumps(d))
    for c in sys.argv[2:]:
        r=subprocess.run(c,shell=True,cwd=HERE+'/build',capture_output=True,text=True); print('\n'.join(l for l in (r.stdout+r.stderr).split('\n') if 'Display' not in l and '#sub' not in l and l))
finally: open(D,'w').write(keep)
