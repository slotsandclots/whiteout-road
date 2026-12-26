"""A picture of every piece by itself, and sheets of them: python3 catalogue.py <folder> [part i of n]"""
import sys, glob
from look import *


def main(folder, i=0, n=1):
    import bpy
    os.makedirs(folder, exist_ok=True); L = sorted(f.split('/')[-1][:-4] for f in glob.glob(WORK + 'p/SM_*.pkl') if '_Far' not in f)[i::n]; start(); world('day', 416, 20); g = ground(r=40)
    for name in L:
        o = place(name, 0, 0); V = np.array([v.co[:] for v in o.data.vertices]); lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; s = np.linalg.norm((hi - lo) * (1, 1, 1.1)); wire = 'Wires' in name; g.location.z = -999 if any(k in name for k in ('Bridge', 'Icicles', 'Wires', 'Hanging', 'River', 'SeaCliff', 'Cornice')) else -.04; d = np.array((-.50, -.82, .30 if s > 3 else .42)); d /= np.linalg.norm(d); shoot(os.path.join(folder, name + '.jpg'), tuple(c + d * s * (1.12 if not wire else .75)), tuple(c), 36); bpy.data.objects.remove(o)


def sheets(folder, out):
    from PIL import Image, ImageDraw
    L = sorted(glob.glob(folder + '/SM_*.jpg')); k = 30
    for a in range(0, len(L), k):
        S = Image.new('RGB', (5 * 416, 6 * 254), (20, 22, 26)); D = ImageDraw.Draw(S)
        for j, f in enumerate(L[a:a + k]): x, y = j % 5 * 416, j // 5 * 254; S.paste(Image.open(f), (x, y)); D.text((x + 6, y + 236), os.path.basename(f)[3:-4], fill=(230, 230, 230))
        S.save('%s-%d.jpg' % (out, a // k + 1), quality=86)


if __name__ == '__main__': sheets(*sys.argv[2:4]) if sys.argv[1] == 'sheets' else main(sys.argv[1], *map(int, sys.argv[2:4]))
