"""Runs a script of tools/characters for one of the strangers, without changing that script.
make.py <person> <script.py> [arguments]        e.g.  make.py fisher boots.py
A stranger borrows the body, and with it the fitting, of somebody who is already made (their `kin` in people.py). Everything written carries the stranger's own name."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); CH=os.path.join(HERE,'..','characters'); sys.path[:0]=[HERE,CH]
from people import PEOPLE
NAME,SCRIPT=sys.argv[1],sys.argv[2]; ME=PEOPLE[NAME]; sys.argv=sys.argv[2:]
WORK=os.path.expanduser(os.environ.get('CHARACTER_WORK','~/character-work'))+'/'; os.environ['CHARACTER']=ME['kin']
import lib
class Kin(str):
    """acts like the kin wherever the scripts ask who it is, but names files after the stranger"""
    def title(s): return NAME.title()
lib.WHO=Kin(ME['kin']); lib.ME=ME; lib.NAME=NAME; lib.HEADS=WORK+'heads/'; kin=WORK+('' if ME['kin']=='walt' else ME['kin']+'/')
lib.ROOT=WORK+NAME+'/'; lib.SRC=lib.ROOT+'src/'; lib.OUT=lib.ROOT+'out/'
for d in('src','work','out','export'): os.makedirs(lib.ROOT+d,exist_ok=True)
lib.WEAR=(*lib.WEAR[:4],ME.get('head',lib.WEAR[4]))
for f in lib.WEAR:                       # the pack's files are borrowed, not copied
    a=lib.SRC+f+'.fbx'
    if not os.path.exists(a):
        b=next(p for p in(kin+'src/'+f+'.fbx',*[WORK+k+'src/'+f+'.fbx' for k in('','dale/','player/','toby/','mara/','irene/','vivian/')]) if os.path.exists(p)); os.symlink(os.path.realpath(b),a)
for f in('body.npz','pants_sim.npz')+(('coat_sim.npz',) if 'coat' not in ME else ()):
    a,b=lib.ROOT+'work/'+f,kin+'work/'+f
    if not os.path.exists(a) and os.path.exists(b) and SCRIPT!=f.replace('.npz','.py'): os.symlink(b,a)
# what differs from the kin is put in where the script looks itself up
SWAP={'parts.py':[("(.0060 if WHO=='player' else .0100)",'.0058'),("(.085 if WHO=='player' else .043)",'.085'),("(2.2 if WHO=='player' else .9)",'2.2')],
      'boots.py':[('=STYLE[WHO]','=ME["boots"]')],'coat_sim.py':[('C_=COATS[WHO]','C_=ME["coat"]')],'pants_build.py':[(".get(WHO,((.018,.018,.020),(.05,.05,.055)))",'.get(0,ME["pants"])'),('TOP={','TOP=ME.get("pants_top") or {')],
      'walt.py':[("if WHO=='mara': r.color_ramp.elements[0].color=(.115,.052,.030,1); r.color_ramp.elements[1].color=(.190,.095,.058,1)",'r.color_ramp.elements[0].color=(*ME["skin"][0],1); r.color_ramp.elements[1].color=(*ME["skin"][1],1)'),("BR=WHO in('vivian','mara','toby')",'BR=ME.get("brown",0)'),("{'toby':1.13}.get(WHO)",'ME.get("head_size")')]}
SWAP.update({k:v for k,v in ME.get('swap',{}).items()})
import importlib.abc,importlib.util
def source(path):
    s=open(path).read(); g=os.path.basename(path)
    for a,b in SWAP.get(g,()): assert a in s,('not found in',g,a); s=s.replace(a,b)
    if g in SWAP: s=s.replace('\n','\nfrom lib import ME\n',1) if s.startswith('"""') and '"""\n' in s.split('\n')[0]+'\n' else 'from lib import ME\n'+s
    return s
class Find(importlib.abc.MetaPathFinder,importlib.abc.Loader):
    def find_spec(s,n,p,t=None): return importlib.util.spec_from_file_location(n,os.path.join(CH,n+'.py'),loader=s) if n+'.py' in SWAP else None
    def create_module(s,spec): return None
    def exec_module(s,m): exec(compile(source(m.__spec__.origin),m.__spec__.origin,'exec'),m.__dict__)
sys.meta_path.insert(0,Find())
p=os.path.join(HERE,SCRIPT) if os.path.exists(os.path.join(HERE,SCRIPT)) else os.path.join(CH,SCRIPT)
exec(compile(source(p),p,'exec'),{'__name__':'__main__','__file__':p})
