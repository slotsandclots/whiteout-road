"""Checks that every asset the data names exists, without needing Unreal.

  python3 tools/check/paths.py assets.txt     (assets.txt: one package name per line, "/Game/Folder/Name", exported on the PC)

Prints what is missing and where it is used. Missing own models are not an error in the game (it falls back), but should be known.
"""
import collections, glob, os, re, sys

root = os.path.join(os.path.dirname(__file__), "..", "..")
have = {l.strip().split(".")[0].lower() for l in open(sys.argv[1], encoding="utf-8-sig") if l.strip().startswith("/Game/")}
if not have: sys.exit("the list holds no /Game/ names")
folders = {h.rsplit("/", i)[0] for h in have for i in range(1, h.count("/"))}
used = collections.defaultdict(set)
for path in glob.glob(os.path.join(root, "data", "*.json")):
    for m in re.finditer(r'"(/Game/[^"]+)"', open(path, encoding="utf-8").read()): used[m.group(1).split(".")[0]].add(os.path.basename(path))
missing = {p: f for p, f in used.items() if p.rstrip("/").lower() not in have | folders}
for p, f in sorted(missing.items()): print(f"missing {p}  ({', '.join(sorted(f))})")
print(f"paths {'OK' if not missing else 'NOT ALL THERE'} ({len(used)} used, {len(missing)} missing, {len(have)} on the PC)")
sys.exit(bool(missing))
