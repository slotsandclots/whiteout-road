"""On the PC, inside Blender: puts the pack's seven heads into the order of the standard MetaHuman head, with match_head.py from ../characters/metahuman.
blender -b --factory-startup -P heads_on_pc.py -- "F:/Whiteout Road/_blender/export" C:/some/folder"""
import glob, os, sys
SRC, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; here = os.path.dirname(os.path.abspath(__file__)); script = os.path.join(here, '..', 'characters', 'metahuman', 'match_head.py'); code = open(script).read(); a = "'F:/Whiteout Road/_blender/import/SK_'+NAME+'_Face.fbx'"; assert a in code, 'match_head.py has changed'; os.makedirs(OUT, exist_ok=True)
for f in glob.glob(SRC + '/**/*ace*.fbx', recursive=True):
    n = os.path.basename(f)[:-4]; k = 'm_002' if n == 'walt_face' else n[:5]
    if k not in ('m_002', 'm_003', 'm_004', 'm_005', 'f_001', 'f_003', 'f_006') or os.path.exists(OUT + '/' + k + '.json'): continue
    sys.argv = ['x', '--', k, OUT + '/' + k + '.json']; exec(compile(code.replace(a, repr(f)), script, 'exec'), {'__name__': '__main__'})
