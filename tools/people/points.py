"""On the PC: turns recipes into the points of a MetaHuman head. The result holds Epic's geometry, so it stays on the PC and never goes into git.
python points.py recipes.json HEADS_FOLDER OUT_FOLDER
HEADS_FOLDER holds m_002.json ... f_006.json and one *_mesh.json, as heads_on_pc.py writes them. Needs numpy."""
import glob, json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shape import shape; from generate import ident
def eye_middles(P, faces):
    """the holes in the face where the eyeballs sit: the two open edges on either side of the nose bridge"""
    n = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]): k = (min(a, b), max(a, b)); n[k] = n.get(k, 0) + 1
    nb = {}
    for (a, b), c in n.items():
        if c == 1: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    loops, seen = [], set()
    for s in nb:
        if s in seen: continue
        st, L = [s], []; seen.add(s)
        while st: a = st.pop(); L.append(a); [(seen.add(b), st.append(b)) for b in nb[a] if b not in seen]
        loops.append(P[L])
    top = P[:, 2].max(); c = [l.mean(0) for l in loops if len(l) > 12 and 1.5 < np.ptp(l[:, 0]) < 4.5]; c = [q for q in c if 2 < abs(q[0]) < 5 and top - 15 < q[2] < top - 7]; r = [max((q for q in c if q[0] * s > 0), key=lambda q: q[1]) for s in (1, -1)]; return np.array(r)
if __name__ == '__main__':
    R, HD, OUT = sys.argv[1:4]; mesh = json.load(open(sorted(glob.glob(os.path.join(HD, '*_mesh.json')))[0])); St = np.array(mesh['standard']); H = {n: np.array(json.load(open(os.path.join(HD, n + '.json')))) for n in ('m_002', 'm_003', 'm_004', 'm_005', 'f_001', 'f_003', 'f_006')}; E = eye_middles(St, mesh['faces']); print('eyes at', E.round(2).tolist()); os.makedirs(OUT, exist_ok=True)
    for r in json.load(open(R)): P = shape(r, St, H, E); json.dump(np.round(P, 4).tolist(), open(os.path.join(OUT, ident(r) + '.json'), 'w')); print(r['role'], 'largest move cm', round(float(np.linalg.norm(P - St, axis=1).max()), 2))
