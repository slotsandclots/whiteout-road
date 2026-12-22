"""Run inside Unreal: brings Vivian in from _blender/import. The work is in import_person.py."""
import os
os.environ['WR_CHARACTER'] = 'Vivian'
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'import_person.py')) as f: exec(compile(f.read(), 'import_person.py', 'exec'))
