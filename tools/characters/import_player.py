"""Run inside Unreal: brings the player in from _blender/import. The work is in import_person.py."""
import os
os.environ['WR_CHARACTER'] = 'Player'
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'import_person.py')) as f: exec(compile(f.read(), 'import_person.py', 'exec'))
