"""On the PC: builds the people of a recipe file one after another, each in a fresh editor, and can be stopped and started again. NEVER RUN YET.
python build_people.py recipes.json POINTS_FOLDER                   shows what it would do
python build_people.py recipes.json POINTS_FOLDER --go              makes them up to hair and skin, then stops so that somebody can look and guess the age
python build_people.py recipes.json POINTS_FOLDER --go --build trucker,nurse      rigs and builds those that were looked at
It never closes anybody's editor: it refuses to start while one is open or when memory is short."""
import argparse, ctypes, json, os, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from generate import ident
HERE = os.path.dirname(os.path.abspath(__file__)); A = argparse.ArgumentParser(); A.add_argument('recipes'); A.add_argument('points'); A.add_argument('--go', action='store_true'); A.add_argument('--build', default=''); A.add_argument('--only', default=''); A.add_argument('--editor', default=os.path.expanduser('~/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe')); A.add_argument('--project', default=os.path.join(HERE, '..', '..', 'WhiteoutRoad', 'WhiteoutRoad.uproject')); A.add_argument('--dest', default='/Game/MetaHumans/WR'); A.add_argument('--minutes', type=int, default=30); a = A.parse_args()
STATE = os.path.join(a.points, 'state.json'); state = json.load(open(STATE)) if os.path.exists(STATE) else {}; words = json.load(open(os.path.join(HERE, 'options.json'), encoding='utf-8'))['hair_words']
def free_gb():
    class M(ctypes.Structure): _fields_ = [('n', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ('total', 'free', 'tp', 'commit', 'tv', 'fv', 'x')]
    m = M(); m.n = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return min(m.free, m.commit) / 2 ** 30
def editor_open():
    p = subprocess.run(['tasklist'], capture_output=True, text=True)
    if p.returncode or 'exe' not in p.stdout: sys.exit('Cannot see which programs run, so nothing is started.')
    return 'unrealeditor' in p.stdout.lower()
build, only = [set(x.split(',')) - {''} for x in (a.build, a.only)]
for r in json.load(open(a.recipes)):
    k = ident(r); had = state.get(k, {}); step = 'build' if r['role'] in build else 'look'; pts = os.path.abspath(os.path.join(a.points, k + '.json'))
    if (only and r['role'] not in only) or (build and step == 'look') or had.get(step) or had.get('build'): continue
    if step == 'build' and not had.get('look'): print(k, 'has not been looked at yet: make the look first'); continue
    print(k, '->', step, '' if os.path.exists(pts) else '(no points yet: run points.py)')
    if not a.go or not os.path.exists(pts): continue
    if editor_open(): sys.exit('An Unreal editor is open. Close it yourself first, it may belong to another project.')
    need = 20 if step == 'build' else 12
    if free_gb() < need: sys.exit('Only %.0f GB of memory free, %d needed.' % (free_gb(), need))
    d = tempfile.mkdtemp(); job, rep = os.path.join(d, 'job.json'), os.path.join(d, 'report.json'); json.dump(dict(recipe=r, points=pts, dest=a.dest, name=k, stop_after=step, finished=had.get('finished', []), report=rep, hair_words=words), open(job, 'w')); t = time.time()
    # one string, because Unreal wants the quotes around the path only: the project folder has a space in its name
    p = subprocess.Popen('"%s" "%s" -ExecutePythonScript="%s" -EnablePlugins=MetaHumanCharacter,PythonScriptPlugin -ini:Engine:[/Script/PythonScriptPlugin.PythonScriptPluginSettings]:bRunPipInstallOnStartup=False -unattended -nosplash' % (a.editor, os.path.abspath(a.project), os.path.join(HERE, 'build_in_editor.py').replace('\\', '/')), env={**os.environ, 'WR_PERSON': job})
    try: p.wait(a.minutes * 60)
    except subprocess.TimeoutExpired: p.kill(); print('stopped after', a.minutes, 'minutes')          # only the editor started here
    q = json.load(open(rep)) if os.path.exists(rep) else dict(ok=False, error='no report'); q['minutes'] = round((time.time() - t) / 60, 1); state.setdefault(k, {})[step] = q if q['ok'] else None; state[k]['last'] = q; state[k]['finished'] = sorted(set(had.get('finished', [])) | set(q.get('done', []))); json.dump(state, open(STATE, 'w'), indent=1); print(json.dumps(q, indent=1))
    if not q['ok']: sys.exit('Stopped at the first failure.')
