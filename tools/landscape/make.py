"""Builds the pieces: python3 make.py [part of a name...]        python3 make.py export writes FBX, the pictures and land.json to out/landscape/"""
import sys, pickle, importlib, glob, json, shutil
from multiprocessing import Pool
from land import *
FILES = [f for f in ('rocks', 'trees', 'rails', 'poles', 'bridge', 'track', 'ice', 'snowworks') if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), f + '.py'))]


def one(a): f, n = a; p = importlib.import_module(f).BUILD[n](n); p.name = n; os.makedirs(WORK + 'p', exist_ok=True); pickle.dump(p, open(WORK + 'p/' + n + '.pkl', 'wb')); V = np.concatenate(p.V); return '%-22s %6d tris  %s  %s' % (n, p.tris(), np.round(np.ptp(V, axis=0), 2), sorted(set(p.M)))


if __name__ == '__main__':
    J = [(f, n) for f in FILES for n in importlib.import_module(f).BUILD if len(sys.argv) < 2 or any(a in n for a in sys.argv[1:])]
    with Pool(4) as P: [print(s, flush=True) for s in P.imap_unordered(one, J, 1)]
