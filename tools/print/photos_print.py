"""Prints the photographs of photos.py in dots, or as a hard photocopy."""
import os, sys, cv2, numpy as np
from press import WORK
OUT = WORK + 'photo/'
def screen(name, lpi=2.6, width=700, tone=1.15, copy=False, color=(26, 23, 20), crop=None, light=1.15):
    """The photograph in printing dots (or as a hard photocopy), as a transparent picture for a page. lpi: size of a dot in pixels of `width`."""
    im = cv2.imread(OUT + name + '.jpg'); 
    if crop: h, w = im.shape[:2]; im = im[int(crop[1] * h):int(crop[3] * h), int(crop[0] * w):int(crop[2] * w)]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; h = int(width * g.shape[0] / g.shape[1]); k = 2; g = cv2.resize(g, (width * k, h * k), interpolation=cv2.INTER_CUBIC); lo, hi = np.percentile(g, (2, 98)); g = np.clip((g - lo) / (hi - lo), 0, 1); g = np.clip((g - .5) * tone + .52, 0, 1)
    if copy: g = cv2.GaussianBlur(g, (0, 0), width * k / 260); r = np.random.default_rng(3); g = g ** light; q = g + r.normal(0, .14, g.shape) + cv2.GaussianBlur(r.normal(0, 1, g.shape).astype(np.float32), (0, 0), 3) * .5; a = np.clip((.50 - q) * 3.8 + .5, 0, 1) * .93
    else: y, x = np.mgrid[0:h * k, 0:width * k]; u, v = (x + y) * .7071, (x - y) * .7071; p = lpi * k; t = (np.cos(u * 2 * np.pi / p) * np.cos(v * 2 * np.pi / p)) ; t = np.searchsorted(np.sort(t.ravel()[::97]), t) / (t.size / 97); a = np.clip(((1 - g) * .92 + .03 - t) * 4 + .5, 0, 1) * .95
    a = cv2.resize(a.astype(np.float32), (width, h), interpolation=cv2.INTER_AREA) if copy else a; o = np.zeros((*a.shape, 4), np.uint8); o[..., :3] = color[::-1]; o[..., 3] = a * 255; f = OUT + '%s_%s.png' % (name, 'copy' if copy else 'dots%d' % int(lpi * 10)) if not crop else OUT + '%s_crop_%s.png' % (name, 'copy' if copy else 'dots%d' % int(lpi * 10)); cv2.imwrite(f, o); return f
